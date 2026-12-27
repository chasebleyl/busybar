using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Models.Orbs;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace BusySpire;

internal sealed record ExtraBlock(string Source, int Amount)
{
    private static readonly (string Name, Func<CombatState, Player, int> Amount)[] Sources =
    [
        ("OSTY", (_, player) => player.IsOstyAlive ? player.Osty!.CurrentHp : 0),
        ("FROST", FrostBlock),
    ];

    /// <summary>Everything besides current block that will stand between the player and enemy attacks.</summary>
    public static IReadOnlyList<ExtraBlock> For(CombatState combat, Player player) =>
        Sources
            .Select(source => new ExtraBlock(source.Name, source.Amount(combat, player)))
            .Where(extra => extra.Amount > 0)
            .ToList();

    private static int FrostBlock(CombatState combat, Player player) =>
        (from owner in combat.Players
         where owner == player || SharesFrost(owner)
         from orb in owner.PlayerCombatState?.OrbQueue.Orbs.OfType<FrostOrb>() ?? []
         let triggers = Hook.ModifyOrbPassiveTriggerCount(combat, orb, 1, out _)
         let block = Hook.ModifyBlock(combat, player.Creature, orb.PassiveVal, ValueProp.Unpowered, null, null, out _)
         select triggers * (int)block).Sum();

    private static bool SharesFrost(Player owner) =>
        owner.Creature.IsAlive && owner.Creature.HasPower<HibernatePower>();
}

using System.Text.Json.Serialization;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Models.Orbs;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace BusySpire;

/// <param name="StopsOnlyAttacks">Osty takes enemy attacks for the player, but not their debuffs or cards.</param>
internal sealed record ExtraBlock(string Source, int Amount, [property: JsonIgnore] bool StopsOnlyAttacks)
{
    private static readonly (string Name, bool StopsOnlyAttacks, Func<CombatState, Player, int> Amount)[] Sources =
    [
        ("OSTY", true, (_, player) => player.IsOstyAlive ? player.Osty!.CurrentHp : 0),
        ("FROST", false, FrostBlock),
    ];

    /// <summary>Everything besides current block that will stand between the player and enemy attacks.</summary>
    public static IReadOnlyList<ExtraBlock> For(CombatState combat, Player player) =>
        Sources
            .Select(source => new ExtraBlock(source.Name, source.Amount(combat, player), source.StopsOnlyAttacks))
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

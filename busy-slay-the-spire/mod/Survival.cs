using System.Reflection;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Models.Potions;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.Models.Relics;

namespace BusySpire;

/// <summary>What a player owns that softens HP loss or undoes a death.</summary>
internal static class Survival
{
    // The game counts this for the relic but keeps it to itself.
    private static readonly PropertyInfo? LostThisTurnCounter =
        typeof(BeatingRemnant).GetProperty("DamageReceivedThisTurn", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);

    /// <summary>In the order the game applies them.</summary>
    public static IReadOnlyList<Func<int, int, int>> Reductions(Player player)
    {
        var reductions = new List<Func<int, int, int>>();
        foreach (var relic in player.Relics.Where(relic => !relic.IsMelted))
        {
            if (relic is TungstenRod)
            {
                var reduction = relic.DynamicVars["HpLossReduction"].IntValue;
                reductions.Add((amount, _) => Math.Max(0, amount - reduction));
            }
            else if (relic is BeatingRemnant)
            {
                var most = relic.DynamicVars["MaxHpLoss"].IntValue;
                reductions.Add((amount, lostThisTurn) => Math.Min(amount, Math.Max(0, most - lostThisTurn)));
            }
        }
        if (player.Creature.GetPower<IntangiblePower>() is not null)
        {
            reductions.Add((amount, _) => Math.Min(amount, 1));
        }
        return reductions;
    }

    /// <summary>Zero without Beating Remnant, the only thing that asks.</summary>
    public static int LostThisTurn(Player player) =>
        player.GetRelic<BeatingRemnant>() is { } relic && LostThisTurnCounter?.GetValue(relic) is decimal lost ? (int)lost : 0;

    /// <summary>The HP each revive leaves the player with. The game uses potions before Lizard Tail.</summary>
    public static IReadOnlyList<int> Revives(Player player)
    {
        var maxHp = player.Creature.MaxHp;
        var revives = player.Potions.OfType<FairyInABottle>().Select(_ => Math.Max(1, (int)(maxHp * 0.3m))).ToList();
        if (player.GetRelic<LizardTail>() is { WasUsed: false, IsMelted: false } tail)
        {
            revives.Add(Math.Max(1, (int)(maxHp * tail.DynamicVars.Heal.BaseValue / 100)));
        }
        return revives;
    }
}

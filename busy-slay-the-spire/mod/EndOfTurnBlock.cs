using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.Models.Relics;
using MegaCrit.Sts2.Core.ValueProps;

namespace BusySpire;

/// <summary>Block a player gains as their turn ends, before anything hits them.</summary>
internal static class EndOfTurnBlock
{
    public static int For(CombatState combat, Player player) =>
        Sources(combat, player)
            .Select(amount => Hook.ModifyBlock(combat, player.Creature, amount, ValueProp.Unpowered, null, null, out _))
            .Sum(block => Math.Max(0, (int)block));

    private static IEnumerable<decimal> Sources(CombatState combat, Player player)
    {
        if (player.Creature.GetPower<PlatingPower>() is { } plating)
        {
            yield return plating.Amount;
        }
        foreach (var relic in player.Relics.Where(relic => !relic.IsMelted))
        {
            var block = relic switch
            {
                // These look for block before anything else on this list, or Frost, has added any.
                Orichalcum or FakeOrichalcum when player.Creature.Block <= 0 => BlockOf(relic),
                CloakClasp => PileType.Hand.GetPile(player).Cards.Count * BlockOf(relic),
                RippleBasin when !HasAttacked(combat, player) => BlockOf(relic),
                _ => 0,
            };
            if (block > 0)
            {
                yield return block;
            }
        }
    }

    private static decimal BlockOf(RelicModel relic) => relic.DynamicVars.Block.BaseValue;

    private static bool HasAttacked(CombatState combat, Player player) =>
        CombatManager.Instance.History.CardPlaysFinished.Any(play =>
            play.HappenedThisTurn(combat) && play.CardPlay.Player == player && play.CardPlay.Card.Type == CardType.Attack);
}

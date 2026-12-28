using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Cards;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace BusySpire;

/// <summary>Damage a player takes from their own hand and debuffs before the enemies act.</summary>
internal sealed record EndOfTurnDamage(int Amount, bool IgnoresBlock)
{
    private const ValueProp FromCard = ValueProp.Unpowered | ValueProp.Move;

    /// <summary>In the order the game deals it.</summary>
    public static IReadOnlyList<EndOfTurnDamage> For(CombatState combat, Player player) =>
        FromHand(player).Concat(FromDebuffs(player))
            .Select(source => Modified(combat, player, source.Amount, source.Props, source.Card))
            .ToList();

    private static IEnumerable<(decimal Amount, ValueProp Props, CardModel? Card)> FromHand(Player player)
    {
        var hand = PileType.Hand.GetPile(player).Cards;
        foreach (var card in hand.Where(card => card.HasTurnEndInHandEffect))
        {
            if (card is Regret)
            {
                yield return (hand.Count, FromCard | ValueProp.Unblockable, card);
            }
            else if (card.DynamicVars.TryGetValue(DamageVar.defaultName, out var damage))
            {
                yield return (damage.BaseValue, ((DamageVar)damage).Props, card);
            }
            else if (card.DynamicVars.TryGetValue(HpLossVar.defaultName, out var hpLoss))
            {
                yield return (hpLoss.BaseValue, FromCard | ValueProp.Unblockable, card);
            }
        }
    }

    private static IEnumerable<(decimal Amount, ValueProp Props, CardModel? Card)> FromDebuffs(Player player)
    {
        // Disintegration waits for every other debuff.
        foreach (var power in player.Creature.Powers.OrderBy(power => power is DisintegrationPower))
        {
            if (power is DisintegrationPower or ConstrictPower or MagicBombPower { Applier.IsDead: false })
            {
                yield return (power.Amount, ValueProp.Unpowered, null);
            }
            else if (power is DemisePower)
            {
                yield return (power.Amount, ValueProp.Unpowered | ValueProp.Unblockable, null);
            }
        }
    }

    private static EndOfTurnDamage Modified(CombatState combat, Player player, decimal amount, ValueProp props, CardModel? card)
    {
        var target = player.Creature;
        // Demise names no dealer, but no modifier that applies to it asks.
        var damage = Hook.ModifyDamage(
            player.RunState, combat, target, target, amount, props, card, null,
            ModifyDamageHookType.All, CardPreviewMode.None, out _);
        return new EndOfTurnDamage(Math.Max(0, (int)damage), props.HasFlag(ValueProp.Unblockable));
    }
}

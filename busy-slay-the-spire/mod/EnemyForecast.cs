using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Models.Orbs;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.Models.Relics;
using MegaCrit.Sts2.Core.ValueProps;

namespace BusySpire;

/// <summary>Works out which enemies will be dead before they can attack.</summary>
internal static class EnemyForecast
{
    /// <summary>Only true when it is certain, because wrongly leaving out an attack is worse than wrongly counting it.</summary>
    public static bool DiesBeforeActing(CombatState combat, Creature enemy)
    {
        if (enemy.Powers.Any(power =>
            power is SlipperyPower or HardenedShellPower or HardToKillPower or IntangiblePower or BufferPower
            || power.ShouldStopCombatFromEnding()
            || !power.ShouldCreatureBeRemovedFromCombatAfterDeath(enemy)))
        {
            return false;
        }
        var endOfTurn = combat.Players.Where(player => player.Creature.IsAlive).Sum(player => EndOfTurnDamage(combat, player, enemy));
        var hp = enemy.CurrentHp - Math.Max(0, endOfTurn - enemy.Block);
        // Poison ignores block. Doom isn't here because enemies only die to it after attacking.
        return hp <= (enemy.GetPower<PoisonPower>()?.CalculateTotalDamageNextTurn() ?? 0);
    }

    private static int EndOfTurnDamage(CombatState combat, Player player, Creature enemy) =>
        Sources(combat, player)
            .Select(amount => Hook.ModifyDamage(
                player.RunState, combat, enemy, player.Creature, amount, ValueProp.Unpowered,
                null, null, ModifyDamageHookType.All, CardPreviewMode.None, out _))
            .Sum(damage => Math.Max(0, (int)damage));

    private static IEnumerable<decimal> Sources(CombatState combat, Player player)
    {
        var orbs = player.PlayerCombatState?.OrbQueue.Orbs ?? [];
        foreach (var bomb in player.Creature.Powers.OfType<TheBombPower>().Where(bomb => bomb.Amount <= 1))
        {
            yield return bomb.DynamicVars.Damage.BaseValue;
        }
        if (player.Creature.GetPower<HailstormPower>() is { } hailstorm
            && orbs.OfType<FrostOrb>().Count() >= hailstorm.DynamicVars["FrostOrbs"].IntValue)
        {
            yield return hailstorm.Amount;
        }
        if (player.GetRelic<StoneCalendar>() is { IsMelted: false } calendar
            && player.PlayerCombatState?.TurnNumber == calendar.DynamicVars["DamageTurn"].IntValue)
        {
            yield return calendar.DynamicVars.Damage.BaseValue;
        }
        if (player.GetRelic<ScreamingFlagon>() is { IsMelted: false } flagon && PileType.Hand.GetPile(player).IsEmpty)
        {
            yield return flagon.DynamicVars.Damage.BaseValue;
        }
        // Obsidian Vice and Lightning strike at random, so their target is only certain when there is one.
        var isAlone = combat.Enemies.Count(enemy => enemy.IsAlive) == 1;
        // Found by name because only the beta has it.
        if (isAlone && player.Relics.FirstOrDefault(relic => relic.Id.Entry == "OBSIDIAN_VICE") is { IsMelted: false } vice)
        {
            yield return PileType.Hand.GetPile(player).Cards.Count * vice.DynamicVars.Damage.BaseValue;
        }
        foreach (var orb in orbs.Where(orb => orb is GlassOrb || (orb is LightningOrb && isAlone)))
        {
            var triggers = Hook.ModifyOrbPassiveTriggerCount(combat, orb, 1, out _);
            for (var trigger = 0; trigger < triggers; trigger++)
            {
                // Glass weakens each time.
                yield return orb is GlassOrb ? Math.Max(0, orb.PassiveVal - trigger) : orb.PassiveVal;
            }
        }
    }
}

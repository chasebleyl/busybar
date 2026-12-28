using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Context;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.MonsterMoves.Intents;
using MegaCrit.Sts2.Core.ValueProps;

namespace BusySpire;

/// <summary>Players are <see cref="PlayerOutlook"/> in combat and <see cref="TravelerStatus"/> outside it.</summary>
internal sealed record Party(bool InCombat, IReadOnlyList<object> Players);

internal sealed record PlayerOutlook(string Character, int Hp, int MaxHp, int Block, IReadOnlyList<ExtraBlock> ExtraBlock, int HpLoss);

internal static class PartyReader
{
    /// <summary>Returns null while a turn is resolving, when block and HP are changing hit by hit.</summary>
    public static Party? Read()
    {
        var combat = CombatManager.Instance.IsInProgress ? CombatManager.Instance.DebugOnlyGetState() : null;
        var me = LocalContext.GetMe(combat);
        if (combat is null || me is null)
        {
            return new Party(InCombat: false, TravelReader.Read());
        }
        var canAct = me.PlayerCombatState?.Phase is PlayerTurnPhase.AutoPrePlay or PlayerTurnPhase.Play;
        if (!canAct)
        {
            return null;
        }
        var players = combat.Players.OrderByDescending(player => player == me).Select(player => Read(combat, player));
        return new Party(InCombat: true, players.ToList<object>());
    }

    private static PlayerOutlook Read(CombatState combat, Player player)
    {
        var creature = player.Creature;
        if (!creature.IsAlive)
        {
            // Enemies pass over a fallen player, so nothing more can hurt them.
            return new PlayerOutlook(player.Character.Id.Entry, 0, creature.MaxHp, 0, [], 0);
        }
        var extraBlock = ExtraBlock.For(combat, player);
        var hpLoss = HpForecast.HpLoss(
            creature.CurrentHp,
            block: creature.Block + extraBlock.Where(extra => !extra.StopsOnlyAttacks).Sum(extra => extra.Amount),
            attackShield: extraBlock.Where(extra => extra.StopsOnlyAttacks).Sum(extra => extra.Amount),
            buffer: creature.GetPower<BufferPower>()?.Amount ?? 0,
            doom: creature.GetPower<DoomPower>()?.Amount ?? 0,
            EndOfTurnDamage.For(combat, player),
            IncomingHits(combat, player));
        return new PlayerOutlook(player.Character.Id.Entry, creature.CurrentHp, creature.MaxHp, creature.Block, extraBlock, hpLoss);
    }

    private static IEnumerable<int> IncomingHits(CombatState combat, Player player) =>
        from enemy in combat.Enemies
        where enemy.IsAlive && enemy.Monster is not null
        from attack in enemy.Monster!.NextMove.Intents.OfType<AttackIntent>()
        from hit in Enumerable.Repeat(DamagePerHit(attack, enemy, player), attack.Repeats)
        select hit;

    // The game's own AttackIntent.GetSingleDamage only answers for the local player.
    private static int DamagePerHit(AttackIntent attack, Creature enemy, Player player)
    {
        var target = player.Creature;
        var damage = Hook.ModifyDamage(
            player.RunState, target.CombatState, target, enemy, attack.DamageCalc?.Invoke() ?? 0, ValueProp.Move,
            null, null, ModifyDamageHookType.All, CardPreviewMode.None, out _);
        return Math.Max(0, (int)damage);
    }
}

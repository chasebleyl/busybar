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
internal sealed record Party(bool InCombat, IReadOnlyList<object> Players)
{
    /// <summary>The same party once the turn is over and there is nobody left to wait for.</summary>
    public Party WithNobodyAwaited() =>
        this with { Players = Players.Select(player => player is PlayerOutlook outlook ? outlook with { IsAwaited = false } : player).ToList() };
}

internal sealed record PlayerOutlook(string Character, int Hp, int MaxHp, int Block, IReadOnlyList<ExtraBlock> ExtraBlock, int HpLoss, bool IsDying, bool IsAwaited);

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
        var awaited = AwaitedPlayer(combat);
        var players = combat.Players.OrderByDescending(player => player == me).Select(player => Read(combat, player, player == awaited));
        return new Party(InCombat: true, players.ToList<object>());
    }

    /// <summary>The one player still taking their turn after everyone else has ended theirs.</summary>
    private static Player? AwaitedPlayer(CombatState combat)
    {
        var living = combat.Players.Where(player => player.Creature.IsAlive).ToList();
        var undecided = living.Where(player => !CombatManager.Instance.IsPlayerReadyToEndTurn(player)).ToList();
        return living.Count > 1 && undecided.Count == 1 ? undecided[0] : null;
    }

    private static PlayerOutlook Read(CombatState combat, Player player, bool isAwaited)
    {
        var creature = player.Creature;
        if (!creature.IsAlive)
        {
            // Enemies pass over a fallen player, so nothing more can hurt them.
            return new PlayerOutlook(player.Character.Id.Entry, 0, creature.MaxHp, 0, [], 0, IsDying: false, IsAwaited: false);
        }
        var extraBlock = ExtraBlock.For(combat, player);
        var block = creature.Block + EndOfTurnBlock.For(combat, player);
        int Extra(Stops stops) => extraBlock.Where(extra => extra.Stops == stops).Sum(extra => extra.Amount);
        var forecast = new HpForecast
        {
            Hp = creature.CurrentHp,
            GuardBeforeBlock = Extra(Stops.AttacksBeforeBlock),
            Block = block + Extra(Stops.Everything),
            GuardAfterBlock = Extra(Stops.AttacksAfterBlock),
            Buffer = creature.GetPower<BufferPower>()?.Amount ?? 0,
            Doom = creature.GetPower<DoomPower>()?.Amount ?? 0,
            LostThisTurn = Survival.LostThisTurn(player),
            Reductions = Survival.Reductions(player),
            Revives = Survival.Revives(player),
        };
        var outlook = forecast.After(EndOfTurnDamage.For(combat, player), IncomingHits(combat, player));
        return new PlayerOutlook(
            player.Character.Id.Entry, creature.CurrentHp, creature.MaxHp, block, extraBlock, outlook.HpLoss, outlook.IsDying, isAwaited);
    }

    private static IEnumerable<int> IncomingHits(CombatState combat, Player player) =>
        from enemy in combat.Enemies
        where enemy.IsAlive && enemy.Monster is not null && !EnemyForecast.DiesBeforeActing(combat, enemy)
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

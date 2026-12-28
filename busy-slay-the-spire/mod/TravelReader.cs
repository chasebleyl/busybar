using System.Reflection;
using MegaCrit.Sts2.Core.Context;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Multiplayer.Game;
using MegaCrit.Sts2.Core.Runs;

namespace BusySpire;

internal sealed record TravelerStatus(string Character, int Hp, int MaxHp, int Gold, int DamageDealt, bool IsAwaited);

/// <summary>Reads the party between fights.</summary>
internal static class TravelReader
{
    // The game only exposes whether anyone else is still being waited for, not who.
    private static readonly FieldInfo? ReadyForNextAct =
        typeof(ActChangeSynchronizer).GetField("_readyPlayers", BindingFlags.Instance | BindingFlags.NonPublic);

    // Main and the beta return different collection types, so a direct call would tie a build to one of them.
    private static readonly PropertyInfo? Events = typeof(EventSynchronizer).GetProperty("Events");

    public static IReadOnlyList<TravelerStatus> Read()
    {
        var run = RunManager.Instance.DebugOnlyGetState();
        var me = LocalContext.GetMe(run);
        if (run is null || me is null || run.IsGameOver)
        {
            return [];
        }
        var awaited = AwaitedPlayer(run);
        return run.Players
            .OrderByDescending(player => player == me)
            .Select(player => new TravelerStatus(
                player.Character.Id.Entry, player.Creature.CurrentHp, player.Creature.MaxHp, player.Gold,
                player.ExtraFields.DamageDealt, player == awaited))
            .ToList();
    }

    /// <summary>The one player who has yet to answer a choice everyone else has answered.</summary>
    private static Player? AwaitedPlayer(RunState run)
    {
        if (run.Players.Count < 2)
        {
            return null;
        }
        return OpenChoices(run)
            .Select(hasAnswered => run.Players.Where(player => !hasAnswered(player)).ToList())
            .FirstOrDefault(undecided => undecided.Count == 1)?[0];
    }

    /// <summary>For each choice the group makes together, whether a player has answered it.</summary>
    private static IEnumerable<Func<Player, bool>> OpenChoices(RunState run)
    {
        var manager = RunManager.Instance;
        // Leaving any room takes a vote on the map, so this also covers shops, rest sites and rewards.
        yield return player => manager.MapSelectionSynchronizer.GetVote(player).HasValue;
        if (manager.TreasureRoomRelicSynchronizer.CurrentRelics is not null)
        {
            yield return player => manager.TreasureRoomRelicSynchronizer.GetPlayerVote(player).voteReceived;
        }
        if (Events?.GetValue(manager.EventSynchronizer) is IEnumerable<EventModel> events
            && events.Any(shared => shared.IsShared && !shared.IsFinished))
        {
            yield return player => manager.EventSynchronizer.GetPlayerVote(player).HasValue;
        }
        if (ReadyForNextAct?.GetValue(manager.ActChangeSynchronizer) is List<bool> ready)
        {
            yield return player => ready[run.GetPlayerSlotIndex(player)];
        }
    }
}

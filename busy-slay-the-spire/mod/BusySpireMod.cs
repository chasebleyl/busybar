using Godot;
using MegaCrit.Sts2.Core.Logging;
using MegaCrit.Sts2.Core.Modding;

namespace BusySpire;

[ModInitializer(nameof(Start))]
public static class BusySpireMod
{
    private const ulong ReadIntervalMs = 100;

    private static readonly PartySender Sender = new();
    private static Party _party = new(InCombat: false, []);
    private static ulong _nextRead;
    private static string? _lastError;

    public static void Start()
    {
        ((SceneTree)Engine.GetMainLoop()).ProcessFrame += OnFrame;
        Log.Info("[BusySpire] started");
    }

    private static void OnFrame()
    {
        if (Time.GetTicksMsec() < _nextRead)
        {
            return;
        }
        _nextRead = Time.GetTicksMsec() + ReadIntervalMs;
        try
        {
            _party = PartyReader.Read() ?? _party.WithNobodyAwaited();
            Sender.Update(_party);
        }
        catch (Exception error) when (error.Message != _lastError)
        {
            _lastError = error.Message;
            Log.Error($"[BusySpire] could not read the party: {error}");
        }
        catch (Exception)
        {
            // Already logged, and a display problem must never interrupt the game.
        }
    }
}

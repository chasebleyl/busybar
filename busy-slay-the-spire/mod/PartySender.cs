using System.Text;
using System.Text.Json;
using MegaCrit.Sts2.Core.Logging;

namespace BusySpire;

/// <summary>Sends the party to the BUSY Spire app, which may not be running.</summary>
internal sealed class PartySender
{
    private static readonly Uri App = new("http://127.0.0.1:8073/party");
    private static readonly TimeSpan Heartbeat = TimeSpan.FromSeconds(2);
    private static readonly JsonSerializerOptions Json = new() { PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower };

    private readonly HttpClient _http = new(new HttpClientHandler { UseProxy = false }) { Timeout = TimeSpan.FromSeconds(1) };
    private Task _sending = Task.CompletedTask;
    private string? _lastBody;
    private DateTime _lastSent;
    private bool? _connected;

    public void Update(IReadOnlyList<PlayerOutlook> players)
    {
        var body = JsonSerializer.Serialize(new { Players = players }, Json);
        var isDue = body != _lastBody || DateTime.UtcNow - _lastSent >= Heartbeat;
        if (!isDue || !_sending.IsCompleted)
        {
            return;
        }
        _lastBody = body;
        _lastSent = DateTime.UtcNow;
        _sending = Task.Run(() => SendAsync(body));
    }

    private async Task SendAsync(string body)
    {
        try
        {
            using var content = new StringContent(body, Encoding.UTF8, "application/json");
            using var response = await _http.PostAsync(App, content);
            response.EnsureSuccessStatusCode();
            Report(connected: true, "connected to the app");
        }
        catch (Exception error) when (error is HttpRequestException or TaskCanceledException)
        {
            Report(connected: false, $"the app is not answering: {error.Message}");
        }
    }

    private void Report(bool connected, string message)
    {
        if (connected != _connected)
        {
            _connected = connected;
            Log.Info($"[BusySpire] {message}");
        }
    }
}

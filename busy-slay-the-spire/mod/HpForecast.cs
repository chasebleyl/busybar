namespace BusySpire;

internal static class HpForecast
{
    /// <param name="block">Everything that absorbs any blockable damage.</param>
    /// <param name="attackShield">What absorbs enemy attacks only, after block runs out.</param>
    /// <param name="buffer">How many times damage that would cost HP is cancelled instead, from any source.</param>
    /// <param name="doom">The player dies if they end their turn with this much HP or less.</param>
    /// <param name="endOfTurn">In the order it lands, because the first to cost HP uses up the buffer.</param>
    /// <param name="attacks">Each enemy hit, in the order it lands.</param>
    public static int HpLoss(
        int hp, int block, int attackShield, int buffer, int doom,
        IReadOnlyList<EndOfTurnDamage> endOfTurn, IEnumerable<int> attacks)
    {
        var beforeEnemies = 0;
        foreach (var damage in endOfTurn)
        {
            beforeEnemies += Unbuffered(damage.IgnoresBlock ? damage.Amount : Absorb(damage.Amount, ref block), ref buffer);
        }
        var total = beforeEnemies;
        foreach (var hit in attacks)
        {
            total += Unbuffered(Absorb(Absorb(hit, ref block), ref attackShield), ref buffer);
        }
        var isDoomed = doom > 0 && hp - beforeEnemies <= doom;
        return isDoomed ? Math.Max(hp, total) : total;
    }

    private static int Absorb(int damage, ref int protection)
    {
        var absorbed = Math.Min(damage, protection);
        protection -= absorbed;
        return damage - absorbed;
    }

    /// <summary>Damage that was already stopped in full doesn't use up any buffer.</summary>
    private static int Unbuffered(int damage, ref int buffer)
    {
        if (damage == 0 || buffer == 0)
        {
            return damage;
        }
        buffer--;
        return 0;
    }
}

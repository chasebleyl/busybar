namespace BusySpire;

internal static class HpForecast
{
    /// <param name="block">Everything that absorbs any blockable damage.</param>
    /// <param name="attackShield">What absorbs enemy attacks only, after block runs out.</param>
    /// <param name="doom">The player dies if they end their turn with this much HP or less.</param>
    public static int HpLoss(
        int hp, int block, int attackShield, int doom, IReadOnlyList<EndOfTurnDamage> endOfTurn, int attacks)
    {
        var direct = endOfTurn.Where(damage => damage.IgnoresBlock).Sum(damage => damage.Amount);
        var blockable = endOfTurn.Where(damage => !damage.IgnoresBlock).Sum(damage => damage.Amount);
        var beforeEnemies = direct + Math.Max(0, blockable - block);
        var blockLeft = Math.Max(0, block - blockable);
        var total = beforeEnemies + Math.Max(0, attacks - blockLeft - attackShield);
        var isDoomed = doom > 0 && hp - beforeEnemies <= doom;
        return isDoomed ? Math.Max(hp, total) : total;
    }
}

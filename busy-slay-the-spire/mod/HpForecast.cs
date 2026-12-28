namespace BusySpire;

/// <param name="HpLoss">Everything that gets past the player's protection, even beyond what kills them.</param>
/// <param name="IsDying">Whether that kills them for good, after anything that would revive them.</param>
internal sealed record HpOutlook(int HpLoss, bool IsDying);

/// <summary>Plays out the damage waiting for a player, hit by hit.</summary>
internal sealed class HpForecast
{
    public required int Hp { get; init; }

    /// <summary>What takes enemy attacks before block does.</summary>
    public int GuardBeforeBlock { get; init; }

    /// <summary>Everything that absorbs any blockable damage.</summary>
    public int Block { get; init; }

    /// <summary>What takes enemy attacks once block runs out.</summary>
    public int GuardAfterBlock { get; init; }

    /// <summary>How many times damage that would cost HP is cancelled instead, from any source.</summary>
    public int Buffer { get; init; }

    /// <summary>The player dies if they end their turn with this much HP or less.</summary>
    public int Doom { get; init; }

    /// <summary>HP already lost since the player's turn began.</summary>
    public int LostThisTurn { get; init; }

    /// <summary>Given an amount about to be lost and what was already lost this turn, returns what is lost instead.</summary>
    public IReadOnlyList<Func<int, int, int>> Reductions { get; init; } = [];

    /// <summary>The HP each revive leaves the player with, in the order they are used.</summary>
    public IReadOnlyList<int> Revives { get; init; } = [];

    /// <param name="endOfTurn">In the order it lands, because the first to cost HP uses up the buffer.</param>
    /// <param name="attacks">Each enemy hit, in the order it lands.</param>
    public HpOutlook After(IEnumerable<EndOfTurnDamage> endOfTurn, IEnumerable<int> attacks)
    {
        var (hp, guardBeforeBlock, block, guardAfterBlock) = (Hp, GuardBeforeBlock, Block, GuardAfterBlock);
        var (buffer, lostThisTurn, revivesUsed, total) = (Buffer, LostThisTurn, 0, 0);
        foreach (var damage in endOfTurn)
        {
            Lose(damage.IgnoresBlock ? damage.Amount : Absorb(damage.Amount, ref block));
        }
        if (Doom > 0 && hp > 0 && hp <= Doom)
        {
            total += hp;
            Die();
        }
        foreach (var hit in attacks)
        {
            Lose(Absorb(Absorb(Absorb(hit, ref guardBeforeBlock), ref block), ref guardAfterBlock));
        }
        return new HpOutlook(total, IsDying: hp <= 0);

        void Lose(int damage)
        {
            damage = Reductions.Aggregate(damage, (amount, reduce) => reduce(amount, lostThisTurn));
            // Damage that was already stopped in full doesn't use up any buffer.
            if (damage > 0 && buffer > 0)
            {
                buffer--;
                return;
            }
            total += damage;
            lostThisTurn += damage;
            if (hp <= 0)
            {
                return;
            }
            hp -= damage;
            if (hp <= 0)
            {
                Die();
            }
        }

        void Die() => hp = revivesUsed < Revives.Count ? Revives[revivesUsed++] : 0;
    }

    private static int Absorb(int damage, ref int protection)
    {
        var absorbed = Math.Min(damage, protection);
        protection -= absorbed;
        return damage - absorbed;
    }
}

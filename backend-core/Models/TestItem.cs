using System;
using System.Collections.Generic;

namespace backend_core.Models;

public partial class TestItem
{
    /// <summary>
    /// Item identifier
    /// </summary>
    public long ItemId { get; set; }

    /// <summary>
    /// Gear / range
    /// </summary>
    public string Gear { get; set; } = null!;

    /// <summary>
    /// Percentage setting
    /// </summary>
    public decimal Percent { get; set; }

    /// <summary>
    /// Lower bound
    /// </summary>
    public decimal LowerLimit { get; set; }

    /// <summary>
    /// Upper bound
    /// </summary>
    public decimal UpperLimit { get; set; }

    /// <summary>
    /// Standard/Ref Value
    /// </summary>
    public decimal? MeasuredValue { get; set; }

    public virtual ICollection<ExperimentResult> ExperimentResults { get; set; } = new List<ExperimentResult>();
}

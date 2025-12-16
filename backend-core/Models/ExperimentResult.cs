using System;
using System.Collections.Generic;

namespace backend_core.Models;

public partial class ExperimentResult
{
    /// <summary>
    /// Result identifier
    /// </summary>
    public long ResultId { get; set; }

    /// <summary>
    /// Experiment reference
    /// </summary>
    public long ExperimentId { get; set; }

    /// <summary>
    /// Test item reference
    /// </summary>
    public long ItemId { get; set; }

    /// <summary>
    /// Secondary voltage
    /// </summary>
    public decimal? SecondaryVoltage { get; set; }

    /// <summary>
    /// Detection time
    /// </summary>
    public DateTime? DetectedTime { get; set; }

    /// <summary>
    /// 1=pass, 0=fail
    /// </summary>
    public bool? PassFlag { get; set; }

    public virtual Experiment Experiment { get; set; } = null!;

    public virtual TestItem Item { get; set; } = null!;
}

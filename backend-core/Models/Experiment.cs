using System;
using System.Collections.Generic;

namespace backend_core.Models;

public partial class Experiment
{
    /// <summary>
    /// Experiment identifier
    /// </summary>
    public long ExperimentId { get; set; }

    /// <summary>
    /// Inspector reference
    /// </summary>
    public long InspectorId { get; set; }

    /// <summary>
    /// Device reference
    /// </summary>
    public string DeviceId { get; set; } = null!;

    /// <summary>
    /// Experiment time
    /// </summary>
    public DateTime ExperimentTime { get; set; }

    public virtual Device Device { get; set; } = null!;

    public virtual ICollection<ExperimentResult> ExperimentResults { get; set; } = new List<ExperimentResult>();

    public virtual Inspector Inspector { get; set; } = null!;
}

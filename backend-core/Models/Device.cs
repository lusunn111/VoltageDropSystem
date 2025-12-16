using System;
using System.Collections.Generic;

namespace backend_core.Models;

public partial class Device
{
    /// <summary>
    /// Device identifier
    /// </summary>
    public string DeviceId { get; set; } = null!;

    /// <summary>
    /// Device name
    /// </summary>
    public string Name { get; set; } = null!;

    /// <summary>
    /// Device model
    /// </summary>
    public string? Model { get; set; }

    /// <summary>
    /// Place of origin
    /// </summary>
    public string? Origin { get; set; }

    /// <summary>
    /// Manufacturer
    /// </summary>
    public string? Manufacturer { get; set; }

    /// <summary>
    /// Submission date
    /// </summary>
    public DateOnly? SubmitDate { get; set; }

    /// <summary>
    /// Production date
    /// </summary>
    public DateOnly? ProductionDate { get; set; }

    [System.Text.Json.Serialization.JsonIgnore]
    public virtual ICollection<Experiment> Experiments { get; set; } = new List<Experiment>();
}

using System;
using System.Collections.Generic;

namespace backend_core.Models;

public partial class Inspector
{
    /// <summary>
    /// Inspector identifier
    /// </summary>
    public long InspectorId { get; set; }

    /// <summary>
    /// Inspector name
    /// </summary>
    public string Name { get; set; } = null!;

    /// <summary>
    /// Phone number
    /// </summary>
    public string? Phone { get; set; }

    [System.Text.Json.Serialization.JsonIgnore]
    public virtual ICollection<Experiment> Experiments { get; set; } = new List<Experiment>();
}

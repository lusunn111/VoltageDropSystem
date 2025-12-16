using System;
using System.Collections.Generic;
using Microsoft.EntityFrameworkCore;
using Pomelo.EntityFrameworkCore.MySql.Scaffolding.Internal;

namespace backend_core.Models;

public partial class AppDbContext : DbContext
{
    public AppDbContext()
    {
    }

    public AppDbContext(DbContextOptions<AppDbContext> options)
        : base(options)
    {
    }

    public DbSet<SysUser> SysUsers { get; set; }
    public virtual DbSet<Device> Devices { get; set; }

    public virtual DbSet<Experiment> Experiments { get; set; }

    public virtual DbSet<ExperimentResult> ExperimentResults { get; set; }

    public virtual DbSet<Inspector> Inspectors { get; set; }

    public virtual DbSet<TestItem> TestItems { get; set; }

    protected override void OnConfiguring(DbContextOptionsBuilder optionsBuilder)
#warning To protect potentially sensitive information in your connection string, you should move it out of source code. You can avoid scaffolding the connection string by using the Name= syntax to read it from configuration - see https://go.microsoft.com/fwlink/?linkid=2131148. For more guidance on storing connection strings, see https://go.microsoft.com/fwlink/?LinkId=723263.
        => optionsBuilder.UseMySql("server=localhost;port=3306;database=appdb;user=root;password=151811", Microsoft.EntityFrameworkCore.ServerVersion.Parse("8.4.7-mysql"));

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder
            .UseCollation("utf8mb4_unicode_ci")
            .HasCharSet("utf8mb4");

        modelBuilder.Entity<Device>(entity =>
        {
            entity.HasKey(e => e.DeviceId).HasName("PRIMARY");

            entity
                .ToTable("device")
                .UseCollation("utf8mb4_0900_ai_ci");

            entity.HasIndex(e => e.Manufacturer, "idx_manufacturer");

            entity.HasIndex(e => e.SubmitDate, "idx_submit_date");

            entity.Property(e => e.DeviceId)
                .HasMaxLength(32)
                .HasComment("Device identifier")
                .HasColumnName("device_id");
            entity.Property(e => e.Manufacturer)
                .HasMaxLength(100)
                .HasComment("Manufacturer")
                .HasColumnName("manufacturer");
            entity.Property(e => e.Model)
                .HasMaxLength(100)
                .HasComment("Device model")
                .HasColumnName("model");
            entity.Property(e => e.Name)
                .HasMaxLength(100)
                .HasComment("Device name")
                .HasColumnName("name");
            entity.Property(e => e.Origin)
                .HasMaxLength(100)
                .HasComment("Place of origin")
                .HasColumnName("origin");
            entity.Property(e => e.ProductionDate)
                .HasComment("Production date")
                .HasColumnName("production_date");
            entity.Property(e => e.SubmitDate)
                .HasComment("Submission date")
                .HasColumnName("submit_date");
        });

        modelBuilder.Entity<Experiment>(entity =>
        {
            entity.HasKey(e => e.ExperimentId).HasName("PRIMARY");

            entity
                .ToTable("experiment")
                .UseCollation("utf8mb4_0900_ai_ci");

            entity.HasIndex(e => e.DeviceId, "idx_device");

            entity.HasIndex(e => e.InspectorId, "idx_inspector");

            entity.HasIndex(e => e.ExperimentTime, "idx_time");

            entity.Property(e => e.ExperimentId)
                .HasComment("Experiment identifier")
                .HasColumnName("experiment_id");
            entity.Property(e => e.DeviceId)
                .HasMaxLength(32)
                .HasComment("Device reference")
                .HasColumnName("device_id");
            entity.Property(e => e.ExperimentTime)
                .HasComment("Experiment time")
                .HasColumnType("datetime")
                .HasColumnName("experiment_time");
            entity.Property(e => e.InspectorId)
                .HasComment("Inspector reference")
                .HasColumnName("inspector_id");

            entity.HasOne(d => d.Device).WithMany(p => p.Experiments)
                .HasForeignKey(d => d.DeviceId)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("fk_exp_device");

            entity.HasOne(d => d.Inspector).WithMany(p => p.Experiments)
                .HasForeignKey(d => d.InspectorId)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("fk_exp_inspector");
        });

        modelBuilder.Entity<ExperimentResult>(entity =>
        {
            entity.HasKey(e => e.ResultId).HasName("PRIMARY");

            entity
                .ToTable("experiment_result")
                .UseCollation("utf8mb4_0900_ai_ci");

            entity.HasIndex(e => e.ExperimentId, "idx_exp");

            entity.HasIndex(e => e.ItemId, "idx_item");

            entity.HasIndex(e => e.PassFlag, "idx_pass");

            entity.Property(e => e.ResultId)
                .HasComment("Result identifier")
                .HasColumnName("result_id");
            entity.Property(e => e.DetectedTime)
                .HasComment("Detection time")
                .HasColumnType("datetime")
                .HasColumnName("detected_time");
            entity.Property(e => e.ExperimentId)
                .HasComment("Experiment reference")
                .HasColumnName("experiment_id");
            entity.Property(e => e.ItemId)
                .HasComment("Test item reference")
                .HasColumnName("item_id");
            entity.Property(e => e.PassFlag)
                .HasComment("1=pass, 0=fail")
                .HasColumnName("pass_flag");
            entity.Property(e => e.SecondaryVoltage)
                .HasPrecision(10, 4)
                .HasComment("Secondary voltage")
                .HasColumnName("secondary_voltage");

            entity.HasOne(d => d.Experiment).WithMany(p => p.ExperimentResults)
                .HasForeignKey(d => d.ExperimentId)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("fk_res_exp");

            entity.HasOne(d => d.Item).WithMany(p => p.ExperimentResults)
                .HasForeignKey(d => d.ItemId)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("fk_res_item");
        });

        modelBuilder.Entity<Inspector>(entity =>
        {
            entity.HasKey(e => e.InspectorId).HasName("PRIMARY");

            entity
                .ToTable("inspector")
                .UseCollation("utf8mb4_0900_ai_ci");

            entity.HasIndex(e => e.Name, "idx_name");

            entity.Property(e => e.InspectorId)
                .HasComment("Inspector identifier")
                .HasColumnName("inspector_id");
            entity.Property(e => e.Name)
                .HasMaxLength(50)
                .HasComment("Inspector name")
                .HasColumnName("name");
            entity.Property(e => e.Phone)
                .HasMaxLength(20)
                .HasComment("Phone number")
                .HasColumnName("phone");
        });

        modelBuilder.Entity<TestItem>(entity =>
        {
            entity.HasKey(e => e.ItemId).HasName("PRIMARY");

            entity
                .ToTable("test_item")
                .UseCollation("utf8mb4_0900_ai_ci");

            entity.Property(e => e.ItemId)
                .HasComment("Item identifier")
                .HasColumnName("item_id");
            entity.Property(e => e.Gear)
                .HasMaxLength(20)
                .HasComment("Gear / range")
                .HasColumnName("gear");
            entity.Property(e => e.LowerLimit)
                .HasPrecision(12, 6)
                .HasComment("Lower bound")
                .HasColumnName("lower_limit");
            entity.Property(e => e.MeasuredValue)
                .HasPrecision(12, 6)
                .HasComment("Standard/Ref Value")
                .HasColumnName("measured_value");
            entity.Property(e => e.Percent)
                .HasPrecision(6, 2)
                .HasComment("Percentage setting")
                .HasColumnName("percent");
            entity.Property(e => e.UpperLimit)
                .HasPrecision(12, 6)
                .HasComment("Upper bound")
                .HasColumnName("upper_limit");
        });
        

        OnModelCreatingPartial(modelBuilder);
    }

    partial void OnModelCreatingPartial(ModelBuilder modelBuilder);
}

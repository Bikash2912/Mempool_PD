# ============================================================
# Extracted from /ORFS/flow/scripts/synth.tcl  (lines ~120-145)
# This is the section that handles SYNTH_HIERARCHICAL and 
# SYNTH_MINIMUM_KEEP_SIZE / keep_hierarchy
# ============================================================

# --- Three synthesis paths: ---

# PATH 1: Partition mode (checkpoint already holds coarse synth + keep_hierarchy)
#   synth -flatten -run coarse:fine {*}$synth_full_args

# PATH 2: Non-hierarchical (SYNTH_HIERARCHICAL = 0)
#   synth -flatten -run :fine {*}$synth_full_args

# PATH 3: Hierarchical (SYNTH_HIERARCHICAL = 1) ← OUR PATH
} else {
  # Perform standard coarse-level synthesis script,
  # defer flattening until we have decided what hierarchy to keep
  synth -run :fine

  if { [env_var_exists_and_non_empty SYNTH_MINIMUM_KEEP_SIZE] } {
    set ungroup_threshold $::env(SYNTH_MINIMUM_KEEP_SIZE)
    puts "Keep modules above estimated size of
      $ungroup_threshold gate equivalents"

    convert_liberty_areas
    keep_hierarchy -min_cost $ungroup_threshold
  } else {
    keep_hierarchy
  }

  # Re-run coarse-level script, this time do pass -flatten
  synth -flatten -run coarse:fine {*}$synth_full_args
}

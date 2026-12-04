# Extra CTS subtrees for 16 I-cache L0 prefetcher latch clock gates
# (gen_latch_i_clk_gate.U2/ZN) that sit downstream of i_clk_inv (INV_X1)
# and are skipped by primary TritonCTS.
set extra_clk_pins [get_pins -quiet *gen_latch_i_clk_gate.U2/ZN]
if { [llength $extra_clk_pins] > 0 } {
  set extra_clk_nets {}
  foreach n [get_nets -of $extra_clk_pins] {
    lappend extra_clk_nets [get_full_name $n]
  }
  puts "INFO: Building CTS subtrees for [llength $extra_clk_nets] gen_latch clock nets..."
  log_cmd clock_tree_synthesis \
    -clk_nets $extra_clk_nets \
    -buf_list CLKBUF_X3 \
    -root_buf CLKBUF_X3 \
    -sink_clustering_enable \
    -repair_clock_nets \
    -dont_use_dummy_load
}

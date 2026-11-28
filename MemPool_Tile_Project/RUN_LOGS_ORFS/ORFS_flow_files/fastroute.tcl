# Extracted from /ORFS/flow/platforms/nangate45/fastroute.tcl
# Platform routing defaults in /ORFS/flow/platforms/nangate45/config.mk:
#   MIN_ROUTING_LAYER = metal2
#   MIN_CLK_ROUTING_LAYER = metal4
#   MAX_ROUTING_LAYER = metal10
set_global_routing_layer_adjustment metal2-metal3 0.5
set_global_routing_layer_adjustment metal4-$::env(MAX_ROUTING_LAYER) 0.25

set_routing_layers -clock $::env(MIN_CLK_ROUTING_LAYER)-$::env(MAX_ROUTING_LAYER)
set_routing_layers -signal $::env(MIN_ROUTING_LAYER)-$::env(MAX_ROUTING_LAYER)

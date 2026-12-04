include $(dir $(DESIGN_CONFIG))/config.mk

export FLOW_VARIANT = hier
export SYNTH_HIERARCHICAL = 1
#export MAX_UNGROUP_SIZE = 1000
export RTLMP_FLOW = True

export SDC_FILE      = ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/mempool_tile_wrap.sdc

#export FLOORPLAN_DEF = ./results/$(PLATFORM)/$(DESIGN_NICKNAME)/$(FLOW_VARIANT)/2_2_floorplan_io.def
export ABC_CLOCK_PERIOD_IN_PS = 6800
#
# RTL_MP Settings
export RTLMP_MAX_INST = 10000
export RTLMP_MIN_INST = 1000
export RTLMP_MAX_MACRO = 12
export RTLMP_MIN_MACRO = 4

# Practical 1000x1000 um Die (~41% starting util), snapped to 0.19 x 1.40 um site grid
export DIE_AREA    = 0 0 1000 1000
export CORE_AREA   = 10.07 11.20 989.90 989.80
export PLACE_PINS_ARGS = -exclude left:0-50 -exclude left:950-1000 -exclude right:* -exclude top:* -exclude bottom:*

export MACRO_PLACE_HALO = 10 10
export MACRO_PLACE_CHANNEL = 20 20

# Extra CTS hook for the 16 L0 I-cache latch clock gates behind i_clk_inv
export EXTRA_CTS_TCL = ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/extra_cts.tcl

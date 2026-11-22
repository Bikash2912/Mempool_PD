# ORFS / Nangate45 notes (read before running)
Original bundle files are untouched in this folder. Typical ORFS placement (convention, not verified on your install):
  <ORFS>/flow/designs/nangate45/mempool_tile/{config.mk,config_hier.mk,*.lef,*.lib,mempool_tile_wrap.sdc,mempool_tile_wrap.v}
config.mk and config_hier.mk use ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/ paths, so the directory name must be `mempool_tile` under platform `nangate45` (lower case in ORFS, `NanGate45` in the TILOS repo).
Do not touch the existing gcd design; add this directory alongside it.

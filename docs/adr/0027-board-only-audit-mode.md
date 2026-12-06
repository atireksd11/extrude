# 0027. Audit boards without schematic parts

The paired PCB pass sits behind the schematic parts guard because the
downstream assembly, pin count, MPN-to-footprint, and firmware cross-checks
need schematic references and pins. Keep that guard in the per-root pass.

After analyzing every schematic root, if none yielded parts, select the first
PCB and parse it with the same error coverage as the paired pass. The ground
plane check uses only PCB zones and pad nets, so both passes share it. Footprint
geometry is the next consumer of the board-only pass.

Record the skipped schematic, pin count, MPN-to-footprint, and assembly checks
against the board. Record a firmware cross-check skip when the input includes
literal pin bindings or UART gates that require a paired schematic. The
independent firmware compile surface still runs. The collector retains its
existing legacy schematic coverage per path.

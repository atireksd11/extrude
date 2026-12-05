# 0026. Preserve semicolons in KiCad PCB spans

The KiCad 5.1.12 PCB parser inherits the generated PCB lexer, which in turn
inherits `DSNLEXER`. Its unquoted atom loop reads up to whitespace or a
parenthesis. A semicolon is ordinary atom content even at the start of a
token. The lexer recognizes a comment when `#` is the first non-blank
character on a line and ignores the remainder of that line.
[PCB parser, lines 60–65](https://github.com/KiCad/kicad-source-mirror/blob/5.1.12/pcbnew/pcb_parser.h#L60-L65)
[PCB lexer generation, lines 553–565](https://github.com/KiCad/kicad-source-mirror/blob/5.1.12/common/CMakeLists.txt#L553-L565)
[Generated lexer base class, lines 229–242](https://github.com/KiCad/kicad-source-mirror/blob/5.1.12/CMakeModules/TokenList2DsnLexer.cmake#L229-L242)
[Separators, lines 473–476](https://github.com/KiCad/kicad-source-mirror/blob/5.1.12/common/dsnlexer.cpp#L473-L476)
[Comment handling, lines 569–571](https://github.com/KiCad/kicad-source-mirror/blob/5.1.12/common/dsnlexer.cpp#L569-L571)
[Atom loop, lines 779–785](https://github.com/KiCad/kicad-source-mirror/blob/5.1.12/common/dsnlexer.cpp#L779-L785)

The previous scanner rejected every unquoted semicolon, including the one
joining the package name and datasheet URL in the U1 description on line
5093 of the OLIMEX ESP32-GATEWAY Rev H board. The scanner now uses its
ordinary atom path for semicolons and skips line-leading hash comments
outside quotes while retaining offsets into the original text.
[OLIMEX Rev H PCB, line 5093](https://github.com/OLIMEX/ESP32-GATEWAY/blob/d45c9bc8120534b130a4f8bb8fa6cd3dc78e4ea0/HARDWARE/Hardware%20revision%20H/ESP32-GATEWAY_Rev_H.kicad_pcb#L5093)

This spec permits the change to `_forms()` ahead of footprint v1. The
form parser still delegates to `kicad-tools`, whose lexer can treat a
semicolon at the start of an atom as a comment. This span change preserves
the Rev H description and leaves that dependency's behavior in place.

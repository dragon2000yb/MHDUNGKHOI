# Repository Guidelines

## Project Structure and Workflow

Open `TESTDUNGKHOI.3dm` in Rhino 8. The original Perspective view shows the unbuilt module on the left and the assembled reference on the right. Work in millimeters. Preserve both modules and test one fin before scaling up.

Build the C# plugin with `MH_DungKhoi\build.cmd` and run `MHDungKhoi` in Rhino 8. Keep geometry recognition independent of file names and object IDs. Only the integration test `test_plugin.py` uses the private local fixture. Never commit CAD files or local credentials.

## Room-specific fin layouts

Use the current room's 3D model and confirmed fabrication requirements. Remeasure each profile, slot, foot, bracket and bore location. Verify symmetry before mirroring A/B. Treat dimensions from TESTDUNGKHOI, V5 and TRAN 304 as project-specific references. Ask about missing fabrication allowances before applying them.

TRAN 304 used 17 mirrored pairs. Each 8 mm acrylic blade had an outer hook extending 10 mm, with a 5 mm gap below the shoulder and a flush bottom. The Ø6 retainer cleared the bracket. The 3D slot stayed 8 mm wide. Only the flat pattern used a 0.5 mm outward offset per side, giving a 9 mm cut width with a centered 3 mm bridge. Recheck the layout and labels for each room.

## Stainless Steel Sleeve and Sheet Metal Bracket

Preserve the original left fin in world coordinates. Never transfer the pose or profile from the built example. Identify the root by proximity to the weld body. Test both upward and downward fins. Trim the curved root, extend it through the main body and split at the actual intersection. Check the unchanged outline against the original within 0.001 mm. Align the weld perimeter to the actual body surface. Hide the original fin reversibly. Keep the reference intact and show the assembly in its installed position unless an exploded view is requested.

- Fit the 8 mm clear acrylic blade into the centered slot of the original stainless sleeve. Measure each sleeve independently and preserve its width. Each cheek measures (width − 8 mm) / 2, or 11 mm for the 30 mm example. Measure the centered source acrylic independently of its final thickness.
- Weld the fixed bracket root to the main body. Slide the removable stainless sleeve over the free end toward the weld.
- Offset the sleeve surfaces inward by 2 mm with `OffsetSrf` or equivalent geometry. Trim the bracket to approximately 120 mm along the insertion axis from the center of the weld. Treat the offset as clearance geometry. Confirm sheet gauge separately.
- Keep each outer section within the envelope of the sections closer to the root. Flatten any projecting bottom to a common plane inside the offset envelope. Keep adjacent faces perpendicular for 90-degree bends. Check the full insertion path.
- Align two Ø6 mounting axes through both sleeve cheeks and bracket walls. Raise them clear of the bottom bend for screw access. V5 places centers 15.45 mm above the bracket floor, 38 mm apart. Adjust pitch to clear the acrylic and the tapered edge. Check actual fastener and tool clearance before fabrication.

## Continuous Acrylic Foot for LED Lighting

Preserve the fin position, outer acrylic contour and LED path. Form one continuous 8 mm thick acrylic foot along the curved lighting span. Offset the seating curve 12 mm inward in the blade plane, normal to the curve. Keep the two end shoulders. Cut a matching continuous 8 mm centered slot in the stainless sleeve, leaving 11 mm per side. A short mounting tab interrupts the light entry edge and must not replace the foot.

For this end fin the seat measures 723.78 mm. Leave 33.90 mm at the root and 42.83 mm at the tip along the curve. The slot spans 647.05 mm and the recessed edge measures 668.03 mm. Derive these spans from each matching reference. Check the entire edge against the sleeve bottom, bracket and intended LED clearance.

## Independent Acrylic Retainer

Place one independent bore through both stainless cheeks and the acrylic foot as close as practical to the root near the main body. V5 measures 6 mm along the slot from its start and 6 mm into the foot. Lower the bracket shoulders locally to clear this bore. Never drill it through the bracket. The prototype uses Ø6 provisionally. Confirm the retainer diameter and edge margins before fabrication.

## Cladding Blocks with MDF Core and LED Slot

For ceiling or wall blocks in painted steel or stainless steel, read `references/KHOI-OP.md` before modelling. These rules do not apply to fins, acrylic feet or brackets. Treat every dimension there as a reference from one room and confirm it for the current project. The `MHDungKhoi` command does not build these blocks yet.

## Validation and Review

Use separate named layers for the sleeve, acrylic and bracket. Reopen the assembled file, run `_SelBadObjects` and check `_ShowEdges`. Expect a closed acrylic solid and open sheet surfaces. Verify three sleeve axes, two bracket axes and one acrylic axis. Capture the installed bracket with the sleeve and blade temporarily hidden, then restore the assembly.

## Quy tắc đã chốt (ưu tiên hơn các mục trên)

- 2026-12-29: Độ dày tôn không cố định, hỏi theo từng việc. Không trừ hao chấn khi trải phôi.
- 2026-12-29: Chốt giữ mica luôn dùng Ø6. Chỉ đổi khi chủ dự án báo.
- 2026-12-30: Tay tôn hở vỏ inox 2 mm mỗi bên.
- 2026-12-30: Hai lỗ vít tay tôn cách nhau 60 mm. Số 38 mm ở phần trên chỉ là của file `TESTDUNGKHOI_V5_LEFT.3dm`.
- 2026-12-30: Tâm chốt mica Ø6 cách mép mica 9 mm, không khoan qua tay tôn. Số 6 mm ở phần trên chỉ là của file `TESTDUNGKHOI_V5_LEFT.3dm`.

Số đo cánh theo phòng nằm trong `references/CANH-MICA.md`.

import SwiftUI

/// Custom 1.65px editorial line + terracotta/marsh-teal accent icons (24x24 grid) used across Civic Ledger.
enum CivicIconKind: String, CaseIterable, Sendable {
    case home, tax, dining, events, beach, parks, schools, meetings, town, ask, alerts, library, search, explore
}

struct CivicIcon: View {
    let kind: CivicIconKind
    var size: CGFloat = 20
    var monoWhite = false

    @Environment(\.colorScheme) private var scheme

    private var inkColor: Color {
        if monoWhite { return .white }
        return scheme == .dark ? Color(red: 0.902, green: 0.929, blue: 0.961) : Color(red: 0.067, green: 0.133, blue: 0.212)
    }

    private var accentRed: Color {
        if monoWhite { return .white }
        return scheme == .dark ? Color(red: 0.941, green: 0.482, blue: 0.431) : Color(red: 0.745, green: 0.263, blue: 0.204)
    }

    private var accentTeal: Color {
        if monoWhite { return Color(red: 0.220, green: 0.776, blue: 0.706) }
        return scheme == .dark ? Color(red: 0.220, green: 0.776, blue: 0.706) : Color(red: 0.153, green: 0.404, blue: 0.361)
    }

    var body: some View {
        Canvas { ctx, canvasSize in
            let s = min(canvasSize.width, canvasSize.height) / 24.0
            func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x * s, y: y * s) }
            func stroke(_ path: Path, _ color: Color, width: CGFloat = 1.65, opacity: Double = 1.0) {
                ctx.stroke(
                    path,
                    with: .color(color.opacity(opacity)),
                    style: StrokeStyle(lineWidth: max(1.1, width * s), lineCap: .round, lineJoin: .round)
                )
            }
            func fill(_ path: Path, _ color: Color) {
                ctx.fill(path, with: .color(color))
            }

            switch kind {
            case .home:
                var house = Path()
                house.move(to: p(3.5, 10.5))
                house.addLine(to: p(12, 3.5))
                house.addLine(to: p(20.5, 10.5))
                house.addLine(to: p(20.5, 20.0))
                house.addLine(to: p(3.5, 20.0))
                house.closeSubpath()
                stroke(house, inkColor)

                var door = Path()
                door.move(to: p(9.5, 20.0))
                door.addLine(to: p(9.5, 13.5))
                door.addLine(to: p(14.5, 13.5))
                door.addLine(to: p(14.5, 20.0))
                stroke(door, accentTeal)

                fill(Path(ellipseIn: CGRect(x: 11 * s, y: 8.2 * s, width: 2 * s, height: 2 * s)), accentRed)

            case .tax:
                let sheet = Path(roundedRect: CGRect(x: 4.5 * s, y: 3 * s, width: 15 * s, height: 18 * s), cornerRadius: 2.5 * s)
                stroke(sheet, inkColor)

                var l1 = Path()
                l1.move(to: p(8.5, 8)); l1.addLine(to: p(15.5, 8))
                stroke(l1, inkColor)

                var l2 = Path()
                l2.move(to: p(8.5, 12)); l2.addLine(to: p(13.5, 12))
                stroke(l2, accentRed, width: 2.0)

                var l3 = Path()
                l3.move(to: p(8.5, 16)); l3.addLine(to: p(11.5, 16))
                stroke(l3, inkColor)

                fill(Path(ellipseIn: CGRect(x: 13.8 * s, y: 14.8 * s, width: 2.4 * s, height: 2.4 * s)), accentTeal)

            case .dining:
                var tray = Path()
                tray.move(to: p(4.5, 15.5)); tray.addLine(to: p(19.5, 15.5))
                stroke(tray, inkColor)

                var dome = Path()
                dome.addArc(center: p(12, 15.5), radius: 6.5 * s, startAngle: .degrees(180), endAngle: .degrees(360), clockwise: false)
                stroke(dome, inkColor)

                var knob = Path()
                knob.move(to: p(10.5, 6.2)); knob.addLine(to: p(13.5, 6.2))
                stroke(knob, inkColor)

                var check = Path()
                check.move(to: p(9.5, 12.2)); check.addLine(to: p(11.2, 13.9)); check.addLine(to: p(14.8, 10.5))
                stroke(check, accentTeal, width: 1.9)

                var base = Path()
                base.move(to: p(6.5, 18.5)); base.addLine(to: p(17.5, 18.5))
                stroke(base, accentRed, width: 1.9)

            case .events:
                let cal = Path(roundedRect: CGRect(x: 3.5 * s, y: 5 * s, width: 17 * s, height: 15.5 * s), cornerRadius: 2.5 * s)
                stroke(cal, inkColor)

                var topBar = Path()
                topBar.move(to: p(3.5, 9.5)); topBar.addLine(to: p(20.5, 9.5))
                topBar.move(to: p(8, 3.2)); topBar.addLine(to: p(8, 6.2))
                topBar.move(to: p(16, 3.2)); topBar.addLine(to: p(16, 6.2))
                stroke(topBar, inkColor)

                fill(Path(roundedRect: CGRect(x: 8 * s, y: 12.5 * s, width: 3.5 * s, height: 3.5 * s), cornerRadius: 0.8 * s), accentRed)

                var line = Path()
                line.move(to: p(14.5, 14.2)); line.addLine(to: p(17, 14.2))
                stroke(line, accentTeal)

            case .beach:
                var pole = Path()
                pole.move(to: p(9, 14.5)); pole.addLine(to: p(9, 4.5))
                stroke(pole, inkColor)

                var flag = Path()
                flag.move(to: p(9, 4.8)); flag.addLine(to: p(17, 7.6)); flag.addLine(to: p(9, 10.6)); flag.closeSubpath()
                fill(flag, accentRed)
                stroke(flag, accentRed, width: 1.4)

                var w1 = Path()
                w1.move(to: p(3, 16.5))
                w1.addCurve(to: p(9, 16.5), control1: p(5, 14.8), control2: p(7, 14.8))
                w1.addCurve(to: p(15, 16.5), control1: p(11, 18.2), control2: p(13, 18.2))
                w1.addCurve(to: p(21, 16.5), control1: p(17, 14.8), control2: p(19, 14.8))
                stroke(w1, accentTeal)

                var w2 = Path()
                w2.move(to: p(3, 20))
                w2.addCurve(to: p(9, 20), control1: p(5, 18.5), control2: p(7, 18.5))
                w2.addCurve(to: p(15, 20), control1: p(11, 21.5), control2: p(13, 21.5))
                w2.addCurve(to: p(21, 20), control1: p(17, 18.5), control2: p(19, 18.5))
                stroke(w2, inkColor, opacity: 0.55)

            case .parks:
                var tree = Path()
                tree.move(to: p(12, 3.5)); tree.addLine(to: p(6.5, 12)); tree.addLine(to: p(10, 12))
                tree.addLine(to: p(5.5, 17.5)); tree.addLine(to: p(18.5, 17.5))
                tree.addLine(to: p(14, 12)); tree.addLine(to: p(17.5, 12)); tree.closeSubpath()
                tree.move(to: p(12, 17.5)); tree.addLine(to: p(12, 21))
                stroke(tree, inkColor)

                var ground = Path()
                ground.move(to: p(6, 20.5))
                ground.addCurve(to: p(18, 20.5), control1: p(8.5, 19.3), control2: p(15.5, 19.3))
                stroke(ground, accentTeal)

            case .schools:
                var book = Path()
                book.move(to: p(3.5, 5.8))
                book.addCurve(to: p(12, 7.0), control1: p(6, 5), control2: p(9, 5.3))
                book.addCurve(to: p(20.5, 5.8), control1: p(15, 5.3), control2: p(18, 5))
                book.addLine(to: p(20.5, 18.5))
                book.addCurve(to: p(12, 19.6), control1: p(18, 17.7), control2: p(15, 18))
                book.addCurve(to: p(3.5, 18.5), control1: p(9, 18), control2: p(6, 17.7))
                book.closeSubpath()
                book.move(to: p(12, 7.0)); book.addLine(to: p(12, 19.6))
                stroke(book, inkColor)

                var mark = Path()
                mark.move(to: p(15.5, 6.4)); mark.addLine(to: p(15.5, 12)); mark.addLine(to: p(17, 10.9)); mark.addLine(to: p(18.5, 12)); mark.addLine(to: p(18.5, 6))
                stroke(mark, accentTeal)

            case .meetings:
                var desk = Path()
                desk.move(to: p(4.5, 20)); desk.addLine(to: p(19.5, 20))
                desk.move(to: p(6.5, 20)); desk.addLine(to: p(6.5, 13.5)); desk.addLine(to: p(17.5, 13.5)); desk.addLine(to: p(17.5, 20))
                stroke(desk, inkColor)
                stroke(Path(ellipseIn: CGRect(x: 9.2 * s, y: 5.2 * s, width: 5.6 * s, height: 5.6 * s)), inkColor)

                var accent = Path()
                accent.move(to: p(8.5, 16.5)); accent.addLine(to: p(12, 16.5))
                stroke(accent, accentTeal)

                var redDot = Path()
                redDot.move(to: p(14.5, 16.5)); redDot.addLine(to: p(16, 16.5))
                stroke(redDot, accentRed, width: 2.2)

            case .town:
                var hall = Path()
                hall.move(to: p(3.5, 9.5)); hall.addLine(to: p(12, 4)); hall.addLine(to: p(20.5, 9.5)); hall.closeSubpath()
                hall.move(to: p(6.5, 9.5)); hall.addLine(to: p(6.5, 18.5))
                hall.move(to: p(12, 9.5)); hall.addLine(to: p(12, 18.5))
                hall.move(to: p(17.5, 9.5)); hall.addLine(to: p(17.5, 18.5))
                stroke(hall, inkColor)

                var base = Path()
                base.move(to: p(3.5, 19.5)); base.addLine(to: p(20.5, 19.5))
                stroke(base, accentRed, width: 1.9)

                fill(Path(ellipseIn: CGRect(x: 11.1 * s, y: 6.3 * s, width: 1.8 * s, height: 1.8 * s)), accentTeal)

            case .ask:
                var bubble = Path()
                bubble.move(to: p(4.5, 6.5))
                bubble.addCurve(to: p(7, 4), control1: p(4.5, 5.1), control2: p(5.6, 4))
                bubble.addLine(to: p(17, 4))
                bubble.addCurve(to: p(19.5, 6.5), control1: p(18.4, 4), control2: p(19.5, 5.1))
                bubble.addLine(to: p(19.5, 14))
                bubble.addCurve(to: p(17, 16.5), control1: p(19.5, 15.4), control2: p(18.4, 16.5))
                bubble.addLine(to: p(10.5, 16.5)); bubble.addLine(to: p(6, 20)); bubble.addLine(to: p(6, 16.5))
                bubble.addCurve(to: p(4.5, 14), control1: p(5.0, 16.3), control2: p(4.5, 15.3))
                bubble.closeSubpath()
                stroke(bubble, inkColor)

                var l1 = Path()
                l1.move(to: p(8.5, 9.2)); l1.addLine(to: p(15.5, 9.2))
                stroke(l1, accentRed, width: 1.8)

                var l2 = Path()
                l2.move(to: p(8.5, 12.2)); l2.addLine(to: p(12.5, 12.2))
                stroke(l2, accentTeal, width: 1.8)

            case .alerts:
                var tri = Path()
                tri.move(to: p(12, 4)); tri.addLine(to: p(20.2, 18.5)); tri.addLine(to: p(3.8, 18.5)); tri.closeSubpath()
                stroke(tri, inkColor)

                var bang = Path()
                bang.move(to: p(12, 9.5)); bang.addLine(to: p(12, 13.5))
                stroke(bang, accentRed, width: 2.0)

                fill(Path(ellipseIn: CGRect(x: 11 * s, y: 15 * s, width: 2 * s, height: 2 * s)), accentRed)

            case .library:
                var folio = Path(roundedRect: CGRect(x: 5 * s, y: 4.5 * s, width: 12.5 * s, height: 17 * s), cornerRadius: 2.0 * s)
                stroke(folio, inkColor)

                var lines = Path()
                lines.move(to: p(5, 8)); lines.addLine(to: p(14, 8))
                lines.move(to: p(5, 12)); lines.addLine(to: p(11, 12))
                stroke(lines, inkColor)

                var tab = Path()
                tab.move(to: p(17.5, 7.5)); tab.addLine(to: p(20, 7.5)); tab.addLine(to: p(20, 16.5)); tab.addLine(to: p(18.75, 15.6)); tab.addLine(to: p(17.5, 16.5))
                stroke(tab, accentTeal)

                var rule = Path()
                rule.move(to: p(8.5, 16)); rule.addLine(to: p(14, 16))
                stroke(rule, accentRed, width: 2.0)

            case .search:
                stroke(Path(ellipseIn: CGRect(x: 4.6 * s, y: 4.6 * s, width: 12.4 * s, height: 12.4 * s)), inkColor)
                var handle = Path()
                handle.move(to: p(15.4, 15.4)); handle.addLine(to: p(20, 20))
                stroke(handle, accentRed, width: 2.0)

            case .explore:
                stroke(Path(roundedRect: CGRect(x: 4 * s, y: 4 * s, width: 6.5 * s, height: 6.5 * s), cornerRadius: 1.5 * s), inkColor)
                stroke(Path(roundedRect: CGRect(x: 13.5 * s, y: 4 * s, width: 6.5 * s, height: 6.5 * s), cornerRadius: 1.5 * s), inkColor)
                stroke(Path(roundedRect: CGRect(x: 4 * s, y: 13.5 * s, width: 6.5 * s, height: 6.5 * s), cornerRadius: 1.5 * s), inkColor)
                stroke(Path(roundedRect: CGRect(x: 13.5 * s, y: 13.5 * s, width: 6.5 * s, height: 6.5 * s), cornerRadius: 1.5 * s), accentTeal)
            }
        }
        .frame(width: size, height: size)
        .accessibilityHidden(true)
    }
}

/// Archival tinted square badge wrapping a CivicIcon.
struct CivicIconBadge: View {
    let kind: CivicIconKind
    var boxSize: CGFloat = 36
    var iconSize: CGFloat = 20

    var body: some View {
        CivicIcon(kind: kind, size: iconSize)
            .frame(width: boxSize, height: boxSize)
            .background(Brand.canvas, in: RoundedRectangle(cornerRadius: 10, style: .continuous))
            .overlay {
                RoundedRectangle(cornerRadius: 10, style: .continuous)
                    .strokeBorder(Brand.hairline, lineWidth: 1)
            }
    }
}

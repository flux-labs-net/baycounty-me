package me.baycounty.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/** Custom 1.65px editorial line + terracotta/marsh-teal accent icons (24x24 grid) used across Civic Ledger. */
enum class CivicIconKind {
    HOME, TAX, DINING, EVENTS, BEACH, PARKS, SCHOOLS, MEETINGS, TOWN, ASK, ALERTS, LIBRARY, SEARCH, EXPLORE
}

@Composable
fun CivicIcon(
    kind: CivicIconKind,
    size: Dp = 20.dp,
    monoWhite: Boolean = false,
    modifier: Modifier = Modifier,
) {
    val dark = Brand.dark
    val ink = when {
        monoWhite -> Color.White
        dark -> Color(0xFFE6EDF5)
        else -> Color(0xFF112236)
    }
    val red = when {
        monoWhite -> Color.White
        dark -> Color(0xFFF07B6E)
        else -> Color(0xFFBE4334)
    }
    val teal = when {
        monoWhite -> Color(0xFF38C6B4)
        else -> Brand.good
    }

    Canvas(modifier.size(size)) {
        val s = minOf(this.size.width, this.size.height) / 24f
        fun strokeStyle(w: Float = 1.65f) = Stroke(
            width = maxOf(1.1f, w * s),
            cap = StrokeCap.Round,
            join = StrokeJoin.Round,
        )
        fun DrawScope.p(x: Float, y: Float) = Offset(x * s, y * s)

        when (kind) {
            CivicIconKind.HOME -> {
                val house = Path().apply {
                    moveTo(3.5f * s, 10.5f * s)
                    lineTo(12f * s, 3.5f * s)
                    lineTo(20.5f * s, 10.5f * s)
                    lineTo(20.5f * s, 20f * s)
                    lineTo(3.5f * s, 20f * s)
                    close()
                }
                drawPath(house, ink, style = strokeStyle())
                val door = Path().apply {
                    moveTo(9.5f * s, 20f * s)
                    lineTo(9.5f * s, 13.5f * s)
                    lineTo(14.5f * s, 13.5f * s)
                    lineTo(14.5f * s, 20f * s)
                }
                drawPath(door, teal, style = strokeStyle())
                drawCircle(red, radius = 1.0f * s, center = p(12f, 9.2f))
            }

            CivicIconKind.TAX -> {
                drawRoundRect(
                    ink, topLeft = p(4.5f, 3f), size = Size(15f * s, 18f * s),
                    cornerRadius = CornerRadius(2.5f * s, 2.5f * s), style = strokeStyle(),
                )
                drawLine(ink, p(8.5f, 8f), p(15.5f, 8f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawLine(red, p(8.5f, 12f), p(13.5f, 12f), strokeWidth = 2.0f * s, cap = StrokeCap.Round)
                drawLine(ink, p(8.5f, 16f), p(11.5f, 16f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawCircle(teal, radius = 1.2f * s, center = p(15f, 16f))
            }

            CivicIconKind.DINING -> {
                drawLine(ink, p(4.5f, 15.5f), p(19.5f, 15.5f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawArc(
                    ink, startAngle = 180f, sweepAngle = 180f, useCenter = false,
                    topLeft = p(5.5f, 9.0f), size = Size(13f * s, 13f * s), style = strokeStyle(),
                )
                drawLine(ink, p(10.5f, 6.2f), p(13.5f, 6.2f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                val check = Path().apply {
                    moveTo(9.5f * s, 12.2f * s); lineTo(11.2f * s, 13.9f * s); lineTo(14.8f * s, 10.5f * s)
                }
                drawPath(check, teal, style = strokeStyle(1.9f))
                drawLine(red, p(6.5f, 18.5f), p(17.5f, 18.5f), strokeWidth = 1.9f * s, cap = StrokeCap.Round)
            }

            CivicIconKind.EVENTS -> {
                drawRoundRect(
                    ink, topLeft = p(3.5f, 5f), size = Size(17f * s, 15.5f * s),
                    cornerRadius = CornerRadius(2.5f * s, 2.5f * s), style = strokeStyle(),
                )
                drawLine(ink, p(3.5f, 9.5f), p(20.5f, 9.5f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawLine(ink, p(8f, 3.2f), p(8f, 6.2f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawLine(ink, p(16f, 3.2f), p(16f, 6.2f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawRoundRect(red, topLeft = p(8f, 12.5f), size = Size(3.5f * s, 3.5f * s), cornerRadius = CornerRadius(0.8f * s, 0.8f * s))
                drawLine(teal, p(14.5f, 14.2f), p(17f, 14.2f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
            }

            CivicIconKind.BEACH -> {
                drawLine(ink, p(9f, 14.5f), p(9f, 4.5f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                val flag = Path().apply {
                    moveTo(9f * s, 4.8f * s); lineTo(17f * s, 7.6f * s); lineTo(9f * s, 10.6f * s); close()
                }
                drawPath(flag, red)
                drawPath(flag, red, style = strokeStyle(1.4f))
                val w1 = Path().apply {
                    moveTo(3f * s, 16.5f * s)
                    cubicTo(5f * s, 14.8f * s, 7f * s, 14.8f * s, 9f * s, 16.5f * s)
                    cubicTo(11f * s, 18.2f * s, 13f * s, 18.2f * s, 15f * s, 16.5f * s)
                    cubicTo(17f * s, 14.8f * s, 19f * s, 14.8f * s, 21f * s, 16.5f * s)
                }
                drawPath(w1, teal, style = strokeStyle())
                val w2 = Path().apply {
                    moveTo(3f * s, 20f * s)
                    cubicTo(5f * s, 18.5f * s, 7f * s, 18.5f * s, 9f * s, 20f * s)
                    cubicTo(11f * s, 21.5f * s, 13f * s, 21.5f * s, 15f * s, 20f * s)
                    cubicTo(17f * s, 18.5f * s, 19f * s, 18.5f * s, 21f * s, 20f * s)
                }
                drawPath(w2, ink.copy(alpha = 0.55f), style = strokeStyle())
            }

            CivicIconKind.PARKS -> {
                val tree = Path().apply {
                    moveTo(12f * s, 3.5f * s); lineTo(6.5f * s, 12f * s); lineTo(10f * s, 12f * s)
                    lineTo(5.5f * s, 17.5f * s); lineTo(18.5f * s, 17.5f * s)
                    lineTo(14f * s, 12f * s); lineTo(17.5f * s, 12f * s); close()
                    moveTo(12f * s, 17.5f * s); lineTo(12f * s, 21f * s)
                }
                drawPath(tree, ink, style = strokeStyle())
                val ground = Path().apply {
                    moveTo(6f * s, 20.5f * s)
                    cubicTo(8.5f * s, 19.3f * s, 15.5f * s, 19.3f * s, 18f * s, 20.5f * s)
                }
                drawPath(ground, teal, style = strokeStyle())
            }

            CivicIconKind.SCHOOLS -> {
                val book = Path().apply {
                    moveTo(3.5f * s, 5.8f * s)
                    cubicTo(6f * s, 5f * s, 9f * s, 5.3f * s, 12f * s, 7f * s)
                    cubicTo(15f * s, 5.3f * s, 18f * s, 5f * s, 20.5f * s, 5.8f * s)
                    lineTo(20.5f * s, 18.5f * s)
                    cubicTo(18f * s, 17.7f * s, 15f * s, 18f * s, 12f * s, 19.6f * s)
                    cubicTo(9f * s, 18f * s, 6f * s, 17.7f * s, 3.5f * s, 18.5f * s)
                    close()
                    moveTo(12f * s, 7f * s); lineTo(12f * s, 19.6f * s)
                }
                drawPath(book, ink, style = strokeStyle())
                val mark = Path().apply {
                    moveTo(15.5f * s, 6.4f * s); lineTo(15.5f * s, 12f * s)
                    lineTo(17f * s, 10.9f * s); lineTo(18.5f * s, 12f * s); lineTo(18.5f * s, 6f * s)
                }
                drawPath(mark, teal, style = strokeStyle())
            }

            CivicIconKind.MEETINGS -> {
                val desk = Path().apply {
                    moveTo(4.5f * s, 20f * s); lineTo(19.5f * s, 20f * s)
                    moveTo(6.5f * s, 20f * s); lineTo(6.5f * s, 13.5f * s); lineTo(17.5f * s, 13.5f * s); lineTo(17.5f * s, 20f * s)
                }
                drawPath(desk, ink, style = strokeStyle())
                drawCircle(ink, radius = 2.8f * s, center = p(12f, 8f), style = strokeStyle())
                drawLine(teal, p(8.5f, 16.5f), p(12f, 16.5f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawLine(red, p(14.5f, 16.5f), p(16f, 16.5f), strokeWidth = 2.2f * s, cap = StrokeCap.Round)
            }

            CivicIconKind.TOWN -> {
                val hall = Path().apply {
                    moveTo(3.5f * s, 9.5f * s); lineTo(12f * s, 4f * s); lineTo(20.5f * s, 9.5f * s); close()
                    moveTo(6.5f * s, 9.5f * s); lineTo(6.5f * s, 18.5f * s)
                    moveTo(12f * s, 9.5f * s); lineTo(12f * s, 18.5f * s)
                    moveTo(17.5f * s, 9.5f * s); lineTo(17.5f * s, 18.5f * s)
                }
                drawPath(hall, ink, style = strokeStyle())
                drawLine(red, p(3.5f, 19.5f), p(20.5f, 19.5f), strokeWidth = 1.9f * s, cap = StrokeCap.Round)
                drawCircle(teal, radius = 0.9f * s, center = p(12f, 7.2f))
            }

            CivicIconKind.ASK -> {
                val bubble = Path().apply {
                    moveTo(4.5f * s, 6.5f * s)
                    cubicTo(4.5f * s, 5.1f * s, 5.6f * s, 4f * s, 7f * s, 4f * s)
                    lineTo(17f * s, 4f * s)
                    cubicTo(18.4f * s, 4f * s, 19.5f * s, 5.1f * s, 19.5f * s, 6.5f * s)
                    lineTo(19.5f * s, 14f * s)
                    cubicTo(19.5f * s, 15.4f * s, 18.4f * s, 16.5f * s, 17f * s, 16.5f * s)
                    lineTo(10.5f * s, 16.5f * s); lineTo(6f * s, 20f * s); lineTo(6f * s, 16.5f * s)
                    cubicTo(5.0f * s, 16.3f * s, 4.5f * s, 15.3f * s, 4.5f * s, 14f * s)
                    close()
                }
                drawPath(bubble, ink, style = strokeStyle())
                drawLine(red, p(8.5f, 9.2f), p(15.5f, 9.2f), strokeWidth = 1.8f * s, cap = StrokeCap.Round)
                drawLine(teal, p(8.5f, 12.2f), p(12.5f, 12.2f), strokeWidth = 1.8f * s, cap = StrokeCap.Round)
            }

            CivicIconKind.ALERTS -> {
                val tri = Path().apply {
                    moveTo(12f * s, 4f * s); lineTo(20.2f * s, 18.5f * s); lineTo(3.8f * s, 18.5f * s); close()
                }
                drawPath(tri, ink, style = strokeStyle())
                drawLine(red, p(12f, 9.5f), p(12f, 13.5f), strokeWidth = 2.0f * s, cap = StrokeCap.Round)
                drawCircle(red, radius = 1.0f * s, center = p(12f, 16f))
            }

            CivicIconKind.LIBRARY -> {
                drawRoundRect(
                    ink, topLeft = p(5f, 4.5f), size = Size(12.5f * s, 17f * s),
                    cornerRadius = CornerRadius(2.0f * s, 2.0f * s), style = strokeStyle(),
                )
                drawLine(ink, p(5f, 8f), p(14f, 8f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                drawLine(ink, p(5f, 12f), p(11f, 12f), strokeWidth = 1.65f * s, cap = StrokeCap.Round)
                val tab = Path().apply {
                    moveTo(17.5f * s, 7.5f * s); lineTo(20f * s, 7.5f * s); lineTo(20f * s, 16.5f * s)
                    lineTo(18.75f * s, 15.6f * s); lineTo(17.5f * s, 16.5f * s)
                }
                drawPath(tab, teal, style = strokeStyle())
                drawLine(red, p(8.5f, 16f), p(14f, 16f), strokeWidth = 2.0f * s, cap = StrokeCap.Round)
            }

            CivicIconKind.SEARCH -> {
                drawCircle(ink, radius = 6.2f * s, center = p(10.8f, 10.8f), style = strokeStyle())
                drawLine(red, p(15.4f, 15.4f), p(20f, 20f), strokeWidth = 2.0f * s, cap = StrokeCap.Round)
            }

            CivicIconKind.EXPLORE -> {
                val r = CornerRadius(1.5f * s, 1.5f * s)
                val sz = Size(6.5f * s, 6.5f * s)
                drawRoundRect(ink, topLeft = p(4f, 4f), size = sz, cornerRadius = r, style = strokeStyle())
                drawRoundRect(ink, topLeft = p(13.5f, 4f), size = sz, cornerRadius = r, style = strokeStyle())
                drawRoundRect(ink, topLeft = p(4f, 13.5f), size = sz, cornerRadius = r, style = strokeStyle())
                drawRoundRect(teal, topLeft = p(13.5f, 13.5f), size = sz, cornerRadius = r, style = strokeStyle())
            }
        }
    }
}

@Composable
fun CivicIconBadge(kind: CivicIconKind, boxSize: Dp = 36.dp, iconSize: Dp = 20.dp) {
    val shape = RoundedCornerShape(10.dp)
    Box(
        Modifier
            .size(boxSize)
            .background(Brand.canvas, shape)
            .border(1.dp, Brand.hairline, shape),
        contentAlignment = Alignment.Center,
    ) {
        CivicIcon(kind = kind, size = iconSize)
    }
}

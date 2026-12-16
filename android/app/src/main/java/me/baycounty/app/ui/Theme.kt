package me.baycounty.app.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import me.baycounty.app.R

/** Colors from the site's tokens (site/tokens.css), with the same dark-mode values as the iOS asset catalog. */
@Immutable
data class BrandColors(
    val navy: Color,
    val navyFill: Color,
    val blue: Color,
    val salmon: Color,
    val salmonFill: Color,
    val amber: Color,
    val good: Color,
    val canvas: Color,
    val surface: Color,
    val sunken: Color,
    val hairline: Color,
    val text: Color,
    val secondary: Color,
    val tertiary: Color,
    val dark: Boolean,
)

private fun rgb(r: Double, g: Double, b: Double) = Color(r.toFloat(), g.toFloat(), b.toFloat())

val LightBrand = BrandColors(
    navy = Color(0xFF112236), navyFill = Color(0xFF112236), blue = Color(0xFF24527A),
    salmon = Color(0xFFBE4334), salmonFill = Color(0xFFA63528), amber = Color(0xFFB4690E),
    good = Color(0xFF27675C), canvas = Color(0xFFF5F2EB), surface = Color(0xFFFCFBF7),
    sunken = Color(0xFFECE7DC), hairline = Color(0xFFDAD4C6),
    text = Color(0xFF112236), secondary = Color(0xFF5A6776), tertiary = Color(0xFF8C97A4), dark = false,
)

val DarkBrand = BrandColors(
    navy = Color(0xFFDCE6F2), navyFill = Color(0xFF1B2D44), blue = Color(0xFF6BB4E8),
    salmon = Color(0xFFF07B6E), salmonFill = Color(0xFFC74B3C), amber = Color(0xFFF2C230),
    good = Color(0xFF38C6B4), canvas = Color(0xFF0B1118), surface = Color(0xFF111A25),
    sunken = Color(0xFF172230), hairline = Color(0xFF213042),
    text = Color(0xFFEAF0F7), secondary = Color(0xFF93A2B4), tertiary = Color(0xFF627285), dark = true,
)

val LocalBrand = staticCompositionLocalOf { LightBrand }

/** The current palette: `Brand.navy` etc. inside composables. */
val Brand: BrandColors @Composable get() = LocalBrand.current

/** Poppins for UI labels; Serif for editorial Civic Ledger headlines; Monospace for data pills/eyebrows. */
val Poppins = FontFamily(
    Font(R.font.poppins_regular, FontWeight.Normal),
    Font(R.font.poppins_medium, FontWeight.Medium),
    Font(R.font.poppins_semibold, FontWeight.SemiBold),
    Font(R.font.poppins_bold, FontWeight.Bold),
)

private val base = Typography()
val AppTypography = Typography(
    displaySmall = base.displaySmall.copy(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold),
    headlineLarge = base.headlineLarge.copy(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold),
    headlineMedium = base.headlineMedium.copy(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 26.sp),
    headlineSmall = base.headlineSmall.copy(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 22.sp, lineHeight = 28.sp),
    titleLarge = base.titleLarge.copy(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 20.sp, lineHeight = 26.sp),
    titleMedium = base.titleMedium.copy(fontFamily = Poppins, fontWeight = FontWeight.SemiBold, fontSize = 16.sp),
    titleSmall = base.titleSmall.copy(fontFamily = Poppins, fontWeight = FontWeight.SemiBold),
)

/** Shorthand text styles used across screens. */
object T {
    val title2 @Composable get() = MaterialTheme.typography.headlineSmall
    val title3 @Composable get() = MaterialTheme.typography.titleLarge
    val headline @Composable get() = MaterialTheme.typography.titleMedium
    val serifLead = TextStyle(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 22.sp, lineHeight = 27.sp)
    val serifTitle = TextStyle(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 18.sp, lineHeight = 23.sp)
    val monoEyebrow = TextStyle(fontFamily = FontFamily.Monospace, fontWeight = FontWeight.SemiBold, fontSize = 10.sp, lineHeight = 14.sp, letterSpacing = 0.8.sp)
    val monoData = TextStyle(fontFamily = FontFamily.Monospace, fontWeight = FontWeight.SemiBold, fontSize = 11.5.sp, lineHeight = 15.sp)
    val body = TextStyle(fontSize = 16.sp, lineHeight = 22.sp)
    val subhead = TextStyle(fontSize = 15.sp, lineHeight = 20.sp)
    val subheadBold = TextStyle(fontSize = 15.sp, lineHeight = 20.sp, fontWeight = FontWeight.SemiBold)
    val footnote = TextStyle(fontSize = 13.sp, lineHeight = 18.sp)
    val caption = TextStyle(fontSize = 12.sp, lineHeight = 16.sp)
    val caption2 = TextStyle(fontSize = 11.sp, lineHeight = 14.sp)
    val number = TextStyle(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 20.sp, lineHeight = 26.sp)
    val bigNumber = TextStyle(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 27.sp, lineHeight = 32.sp)
}

@Composable
fun BayCountyTheme(dark: Boolean = isSystemInDarkTheme(), content: @Composable () -> Unit) {
    val b = if (dark) DarkBrand else LightBrand
    val scheme = if (dark) darkColorScheme(
        primary = b.navy, onPrimary = Color.Black, secondary = b.salmon, background = b.canvas, surface = b.surface,
        onBackground = b.text, onSurface = b.text, surfaceVariant = b.sunken, onSurfaceVariant = b.secondary,
        outline = b.hairline, outlineVariant = b.hairline, surfaceContainer = b.surface, surfaceContainerHigh = b.surface,
        surfaceContainerLow = b.surface, primaryContainer = b.navyFill, onPrimaryContainer = Color.White,
    ) else lightColorScheme(
        primary = b.navy, onPrimary = Color.White, secondary = b.salmon, background = b.canvas, surface = b.surface,
        onBackground = b.text, onSurface = b.text, surfaceVariant = b.sunken, onSurfaceVariant = b.secondary,
        outline = b.hairline, outlineVariant = b.hairline, surfaceContainer = b.surface, surfaceContainerHigh = b.surface,
        surfaceContainerLow = b.surface, primaryContainer = b.navyFill, onPrimaryContainer = Color.White,
    )
    CompositionLocalProvider(LocalBrand provides b) {
        MaterialTheme(colorScheme = scheme, typography = AppTypography, content = content)
    }
}

/** Matches the CRA Spending page: Spent green, Committed blue, Budgeted amber, Proposed salmon. */
@Composable
fun statusColor(s: String): Color = when (s) {
    "Spent" -> Brand.good
    "Committed" -> Brand.blue
    "Budgeted" -> Brand.amber
    "Proposed" -> Brand.salmon
    else -> Brand.secondary
}

/** Group colors, matching the website's --s1...--s5 series. */
@Composable
fun taxColor(group: String): Color = when (group) {
    "school" -> Brand.navy
    "county" -> Brand.blue
    "city" -> Brand.salmon
    "countysvc" -> Brand.amber
    else -> Brand.good
}

/** The four tones the site gives its icons and badges. */
enum class Tone { BLUE, TEAL, AMBER, SALMON }

@Composable
fun Tone.color(): Color = when (this) {
    Tone.BLUE -> Brand.navy
    Tone.TEAL -> Brand.good
    Tone.AMBER -> Brand.amber
    Tone.SALMON -> Brand.salmon
}

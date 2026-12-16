package me.baycounty.app.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.util.Locale
import kotlin.math.abs
import kotlin.math.roundToInt
import me.baycounty.app.Route
import me.baycounty.app.ui.*
import me.baycounty.kit.Format
import me.baycounty.kit.HomeTiles
import me.baycounty.kit.TaxCalculator

/**
 * Civic Ledger novice-first property tax sheet: interactive district switcher, assessed value slider,
 * Homestead toggle, plain-English cents breakdown, 7-year trend bars, and a collapsible drawer for
 * raw millage rates and deeper tax tools. Mirrors iOS TaxBillView.
 */
@Composable
fun TaxBillScreen(districtID: String?) {
    val store = LocalStore.current
    LaunchedEffect(Unit) { store.loadTax() }
    val m = store.taxModel
    var pickedDistrictID by rememberSaveable { mutableStateOf<String?>(null) }
    var homeValueFloat by rememberSaveable { mutableFloatStateOf(HomeTiles.SAMPLE_VALUE.toFloat()) }
    var homestead by rememberSaveable { mutableStateOf(true) }
    var showDeeper by rememberSaveable { mutableStateOf(false) }
    var districtMenuOpen by remember { mutableStateOf(false) }

    Screen("Your tax bill", onRefresh = { store.loadTax() }, spacing = 18) {
        if (m == null || m.districts.isEmpty()) {
            item { val e = store.appError("tax.json"); if (e != null) Unavailable("Couldn't load your tax bill", e) else Loading() }
            return@Screen
        }
        val target = pickedDistrictID ?: districtID ?: store.savedDistrict
        val d = m.districts.firstOrNull { it.id == target }
            ?: m.districts.firstOrNull { it.id == store.savedDistrict }
            ?: m.districts.first()
        val homeValue = ((homeValueFloat / 10_000f).roundToInt() * 10_000).toDouble().coerceIn(100_000.0, 750_000.0)
        val e = TaxCalculator.estimate(m, d, homeValue, homestead)
        val name = { g: String -> if (g == "city") TaxCalculator.cityName(m, d) else m.groupName(g) }
        val change = if (e.trend.size >= 2) e.trend[e.trend.size - 1].total - e.trend[e.trend.size - 2].total else null
        val latestMills = d.total.lastOrNull() ?: 0.0
        val millsFormatted = String.format(Locale.US, "%.4f", latestMills)
        val monthly = Math.rint(e.total / 12.0)

        // Header & Interactive District Switcher Pill
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(
                    "YOUR PROPERTY TAX · ${e.trend.lastOrNull()?.fy.orEmpty()}".uppercase(),
                    style = T.monoEyebrow, color = Brand.salmon,
                    modifier = Modifier.semantics { heading() },
                )
                Box {
                    Row(
                        Modifier
                            .heightIn(min = 38.dp)
                            .clip(CircleShape)
                            .background(Brand.surface, CircleShape)
                            .border(1.5.dp, Brand.navy.copy(alpha = 0.7f), CircleShape)
                            .clickable(role = Role.Button) { districtMenuOpen = true }
                            .padding(horizontal = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        Box(Modifier.size(7.dp).background(Brand.salmon, CircleShape))
                        Text(
                            "${d.label} · $millsFormatted mills",
                            style = T.subheadBold,
                            color = Brand.text,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                        Icon(icon("chevron.down"), null, tint = Brand.secondary, modifier = Modifier.size(14.dp))
                    }
                    DropdownMenu(expanded = districtMenuOpen, onDismissRequest = { districtMenuOpen = false }) {
                        for (dist in m.districts) {
                            DropdownMenuItem(
                                text = { Text(dist.label, style = T.subhead) },
                                trailingIcon = { if (dist.id == d.id) Icon(icon("checkmark"), null, tint = Brand.salmon) },
                                onClick = { pickedDistrictID = dist.id; districtMenuOpen = false },
                            )
                        }
                    }
                }
            }
        }

        // Hero Archival Total Card
        item {
            val shape = RoundedCornerShape(16.dp)
            Column(
                Modifier
                    .fillMaxWidth()
                    .clip(shape)
                    .background(Brand.surface, shape)
                    .border(1.5.dp, Brand.navy.copy(alpha = 0.7f), shape)
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(
                        Format.money(e.total),
                        style = TextStyle(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 40.sp, lineHeight = 46.sp),
                        color = Brand.text,
                        modifier = Modifier.weight(1f),
                    )
                    CivicPill("${Format.money(monthly)} / mo", Brand.good)
                }
                Text(
                    "Estimated for a ${Format.compactMoney(homeValue)} home ${if (homestead) "with" else "without"} Florida Homestead in ${d.label}.",
                    style = T.subhead, color = Brand.secondary,
                )
                StackBar(e.byGroup.map { Triple(name(it.group), it.amount, taxColor(it.group)) })
            }
        }

        // Interactive Home Value Slider + Homestead Toggle
        item {
            Column(Modifier.fillMaxWidth().card(16.dp).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("Assessed home value", style = T.subheadBold, color = Brand.text, modifier = Modifier.weight(1f))
                    Text(
                        Format.money(homeValue),
                        style = T.headline.copy(fontFamily = FontFamily.Monospace, fontWeight = FontWeight.Bold),
                        color = Brand.navy,
                    )
                }
                Slider(
                    value = homeValueFloat,
                    onValueChange = { homeValueFloat = ((it / 10_000f).roundToInt() * 10_000).toFloat().coerceIn(100_000f, 750_000f) },
                    valueRange = 100_000f..750_000f,
                    colors = SliderDefaults.colors(
                        thumbColor = Brand.salmon,
                        activeTrackColor = Brand.salmon,
                        inactiveTrackColor = Brand.sunken,
                    ),
                )
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("\$100K", style = T.caption2.copy(fontFamily = FontFamily.Monospace), color = Brand.secondary)
                    Text("Drag to match your home", style = T.caption2, color = Brand.secondary)
                    Text("\$750K", style = T.caption2.copy(fontFamily = FontFamily.Monospace), color = Brand.secondary)
                }
                RowDivider()
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clickable(role = Role.Switch) { homestead = !homestead }
                        .padding(top = 2.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text("Florida Homestead Exemption", style = T.subheadBold, color = Brand.text)
                        Text("Up to \$50,000 off taxable value for primary residents", style = T.caption, color = Brand.secondary)
                    }
                    CivicPill(if (homestead) "Included" else "Off", if (homestead) Brand.good else Brand.secondary)
                }
            }
        }

        // Plain-English Cents Breakdown
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("WHERE EVERY DOLLAR GOES", style = T.monoEyebrow, color = Brand.secondary)
                CardList {
                    e.byGroup.forEachIndexed { idx, g ->
                        val pct = if (e.total > 0) ((g.amount / e.total) * 100).roundToInt() else 0
                        val pctText = if (g.amount > 0 && pct == 0) "<1%" else "$pct%"
                        val centsText = if (g.amount > 0 && pct == 0) "Under 1¢ of every tax dollar" else "${pct}¢ of every tax dollar"
                        Row(
                            Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 11.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            Box(Modifier.width(4.dp).height(34.dp).background(taxColor(g.group), RoundedCornerShape(3.dp)))
                            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                Text(name(g.group), style = T.subheadBold, color = Brand.text)
                                Text(centsText, style = T.caption, color = Brand.secondary)
                            }
                            Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                Text(Format.money(g.amount), style = T.subheadBold, color = Brand.text)
                                Text(pctText, style = T.caption.copy(fontFamily = FontFamily.Monospace), color = Brand.secondary)
                            }
                        }
                        if (idx < e.byGroup.lastIndex) RowDivider(30.dp)
                    }
                }
            }
        }

        // 7-Year Trend Mini Bar Chart
        if (e.trend.isNotEmpty()) item {
            val maxTotal = (e.trend.maxOfOrNull { it.total } ?: 1.0).coerceAtLeast(1.0)
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("TAX HISTORY · SAME HOME VALUE", style = T.monoEyebrow, color = Brand.secondary, modifier = Modifier.weight(1f))
                    if (change != null && abs(change) >= 1) {
                        CivicPill(
                            "${if (change > 0) "Up" else "Down"} ${Format.money(abs(change))} YoY",
                            if (change > 0) Brand.salmon else Brand.good,
                        )
                    }
                }
                Column(Modifier.fillMaxWidth().card(16.dp).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Row(
                        Modifier.fillMaxWidth().heightIn(min = 104.dp),
                        verticalAlignment = Alignment.Bottom,
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        e.trend.forEachIndexed { idx, yr ->
                            val isLatest = idx == e.trend.lastIndex
                            val barHeight = (14.0 + (yr.total / maxTotal) * 54.0).dp
                            val shortFY = yr.fy.replace("FY20", "'").replace("FY", "")
                            Column(
                                Modifier.weight(1f),
                                horizontalAlignment = Alignment.CenterHorizontally,
                                verticalArrangement = Arrangement.spacedBy(4.dp),
                            ) {
                                if (idx == 0 || isLatest) {
                                    Text(
                                        Format.compactMoney(yr.total),
                                        style = T.caption2.copy(fontFamily = FontFamily.Monospace, fontWeight = if (isLatest) FontWeight.Bold else FontWeight.Medium, fontSize = 9.5.sp),
                                        color = if (isLatest) Brand.salmon else Brand.secondary,
                                        maxLines = 1,
                                    )
                                }
                                Box(
                                    Modifier
                                        .fillMaxWidth()
                                        .height(barHeight)
                                        .background(if (isLatest) Brand.salmon else Brand.good.copy(alpha = 0.65f), RoundedCornerShape(4.dp)),
                                )
                                Text(
                                    shortFY,
                                    style = T.caption2.copy(fontFamily = FontFamily.Monospace, fontWeight = if (isLatest) FontWeight.Bold else FontWeight.Medium, fontSize = 10.sp),
                                    color = if (isLatest) Brand.text else Brand.secondary,
                                )
                            }
                        }
                    }
                    if (change != null && abs(change) >= 1) {
                        Text(
                            "${if (change > 0) "Up" else "Down"} ${Format.money(abs(change))} from last year for the same ${Format.compactMoney(homeValue)} home.",
                            style = T.caption, color = Brand.secondary,
                        )
                    }
                }
            }
        }

        // Collapsible Raw Millage & Dataset Drawer
        item {
            val drawerShape = RoundedCornerShape(14.dp)
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(drawerShape)
                        .background(Brand.sunken, drawerShape)
                        .border(1.dp, Brand.hairline, drawerShape)
                        .clickable(role = Role.Button) { showDeeper = !showDeeper }
                        .padding(14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    Icon(icon("percent"), null, tint = Brand.navy, modifier = Modifier.size(18.dp))
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text("Dig into millage rates & 5 tax tools", style = T.subheadBold, color = Brand.text)
                        Text("Line-by-line table, Amendment 3, fees & exemptions", style = T.caption, color = Brand.secondary)
                    }
                    Icon(icon(if (showDeeper) "chevron.up" else "chevron.down"), null, tint = Brand.secondary, modifier = Modifier.size(16.dp))
                }
                AnimatedVisibility(visible = showDeeper) {
                    CardList {
                        store.home?.let { home ->
                            RouteRow(Route.Address(home), "Exact estimate for your home", home.display, "house")
                            RowDivider(50.dp)
                        }
                        RouteRow(Route.TaxCalculator(d.id, homeValue, homestead), "Every line & millage rate", symbol = "percent")
                        RowDivider(50.dp)
                        RouteRow(Route.Amendment3(d.id, homeValue, homestead), "Amendment 3 tax forecast", symbol = "sparkles")
                        RowDivider(50.dp)
                        RouteRow(Route.Dataset("fees-assessments"), "Fees on your bill", symbol = "doc.plaintext")
                        RowDivider(50.dp)
                        RouteRow(Route.Dataset("property-tax-exemptions"), "Exemptions you may qualify for", symbol = "shield")
                        RowDivider(50.dp)
                        RouteRow(Route.Dataset("property-tax-rates"), "Who set these rates", "Every taxing authority, by year", "chart.line.uptrend.xyaxis")
                    }
                }
            }
        }
    }
}

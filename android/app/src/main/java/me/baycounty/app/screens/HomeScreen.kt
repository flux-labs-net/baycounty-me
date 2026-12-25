package me.baycounty.app.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import me.baycounty.app.Account
import me.baycounty.app.Route
import me.baycounty.app.Tab
import me.baycounty.app.ui.*
import me.baycounty.kit.AlertArea
import me.baycounty.kit.Dates
import me.baycounty.kit.Emergency
import me.baycounty.kit.Events
import me.baycounty.kit.Format
import me.baycounty.kit.HomeTiles
import me.baycounty.kit.Meeting
import me.baycounty.kit.Outdoors
import me.baycounty.kit.TaxCalculator
import me.baycounty.kit.TodayBrief
import me.baycounty.kit.UtilityLookup
import me.baycounty.kit.Row as DataRow
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

private val LocalTenure @Composable get() = LocalStore.current.tenure ?: HomeTiles.Tenure.UNSET

/**
 * Civic Ledger My Street Home screen (Pocket Civic Almanac + Neighborhood Concierge hybrid):
 * editorial masthead with Place Switcher pill, 3-cell hairline status strip, lead summary card,
 * tenure-aware Tax Slice or Utilities card, Concierge quick-action rows, My Address & Weekend events.
 */
@Composable
fun HomeScreen() {
    val store = LocalStore.current
    val nav = LocalNav.current
    val home = store.home
    var utilities by remember(home?.id) { mutableStateOf(home?.let { store.utilities[it.id] }) }
    var showSetup by remember { mutableStateOf(false) }
    var showPlaceSwitcher by remember { mutableStateOf(false) }
    var liveNotices by remember { mutableStateOf<List<DataRow>?>(null) }
    var simpleMode by rememberSaveable { mutableStateOf(true) }

    LaunchedEffect(Unit) {
        store.loadTax(); store.loadAmendment3(); store.load(listOf(Events.DATASET, "beach-conditions", "emergency-notices", "restaurants"))
        liveNotices = runCatching { Emergency.parseFeed(store.client.get(Emergency.FEED_PATH).data).notices }.getOrNull()
    }
    LaunchedEffect(home?.id) { utilities = home?.let { runCatching { store.loadUtilities(it) }.getOrNull() } }

    if (showSetup) { HomeSetupScreen { showSetup = false }; return }

    val notices = liveNotices ?: store.rows["emergency-notices"] ?: emptyList()
    val activeNotices = notices.filter { it.string("status") == "active" }
    val activeTown = if (home == null) Account.me?.home?.town else utilities?.let { if (it.area == "county") "Bay County" else it.areaName } ?: Account.me?.home?.town
    val placeLabel = activeTown?.takeIf { it.isNotBlank() } ?: "Bay County"

    if (showPlaceSwitcher) {
        PlaceSwitcherSheet(
            activeTown = activeTown,
            onDismiss = { showPlaceSwitcher = false },
            onEditHome = { showSetup = true },
            onSelectGov = { govID -> nav.push(Route.Gov(govID)) },
        )
    }

    LazyColumn(
        Modifier.fillMaxSize().background(Brand.canvas).statusBarsPadding(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 8.dp, bottom = 108.dp),
        verticalArrangement = Arrangement.spacedBy(15.dp),
    ) {
        item {
            CivicMasthead(
                placeLabel = placeLabel,
                hasAlerts = activeNotices.isNotEmpty(),
                signedIn = Account.signedIn,
                simpleMode = simpleMode,
                onToggleMode = { simpleMode = !simpleMode },
                onBrandTap = { nav.push(Route.About) },
                onPlaceTap = { showPlaceSwitcher = true },
                onAlertsTap = { nav.push(Route.Emergency) },
                onAccountTap = { nav.push(Route.MyHome) },
            )
        }
        HomeTiles.alert(notices)?.let { a -> item { AlertStrip(a) } }
        AlertArea.firstMapped(notices)?.let { (n, area) -> item { AlertMapCard(n, area) } }
        if (simpleMode) {
            item { CalmTodayCard(utilities, activeNotices) }
            item { TenureLeadCard(utilities) }
            item { GoingOutGrid() }
            item { CalmAskCard { nav.select(Tab.SEARCH) } }
        } else {
            item { StatusStrip(utilities, activeNotices.size, store.rows["beach-conditions"] ?: emptyList()) }
            item { LeadEditorialCard(utilities, activeTown, activeNotices) }
            item { TenureLeadCard(utilities) }
            item { ConciergeRows() }
            item { AddressCard { showSetup = true } }
            item { WeekendSection() }
        }
        item {
            Column(Modifier.fillMaxWidth().padding(top = 4.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(6.dp)) {
                FreshnessNote()
                PoweredByFlux()
            }
        }
    }
}

@Composable
private fun StatusStrip(utilities: UtilityLookup?, alertCount: Int, beachRows: List<DataRow>) {
    val nav = LocalNav.current
    val store = LocalStore.current
    val now = Outdoors.forecast(beachRows).firstOrNull()
    val flag = now?.string("flag_color") ?: "Check"
    val flagColor = when (flag) {
        "Double red", "Red" -> Brand.salmon
        "Yellow" -> Brand.amber
        "Green" -> Brand.good
        else -> Brand.blue
    }
    val trashDay = utilities?.pickup?.firstOrNull { it.service == "garbage" }?.days
        ?: utilities?.pickup?.firstOrNull()?.days
        ?: if (store.home == null) "Set addr." else "Schedule"
    val trashShort = trashDay.split(",").first().trim()

    Row(
        Modifier.fillMaxWidth().height(IntrinsicSize.Min)
            .clip(RoundedCornerShape(12.dp))
            .background(Brand.hairline, RoundedCornerShape(12.dp))
            .border(1.dp, Brand.hairline, RoundedCornerShape(12.dp)),
        horizontalArrangement = Arrangement.spacedBy(1.dp),
    ) {
        StripCell("BEACHES", flag, flagColor, Modifier.weight(1f).fillMaxHeight()) { nav.push(Route.Beaches) }
        StripCell("ALERTS", if (alertCount == 0) "0 Active" else "$alertCount Active", if (alertCount == 0) Brand.good else Brand.salmon, Modifier.weight(1f).fillMaxHeight()) { nav.push(Route.Emergency) }
        StripCell("TRASH DAY", trashShort, if (utilities == null) Brand.secondary else Brand.amber, Modifier.weight(1f).fillMaxHeight()) { nav.push(Route.Utilities(store.home)) }
    }
}

@Composable
private fun StripCell(title: String, value: String, dotColor: Color, modifier: Modifier, onClick: () -> Unit) {
    Column(
        modifier.background(Brand.surface).clickable(onClick = onClick).padding(horizontal = 10.dp, vertical = 9.dp),
        verticalArrangement = Arrangement.spacedBy(3.dp),
    ) {
        Text(title, style = T.monoEyebrow.copy(fontSize = 9.5.sp), color = Brand.secondary, maxLines = 1)
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
            Box(Modifier.size(7.dp).background(dotColor, CircleShape))
            Text(value, style = T.caption.copy(fontWeight = FontWeight.Bold), color = Brand.text, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
    }
}

@Composable
private fun AlertStrip(a: HomeTiles.Alert) {
    val nav = LocalNav.current
    Row(
        Modifier.fillMaxWidth().background(Brand.amber.copy(alpha = 0.16f), RoundedCornerShape(14.dp)).clickable { nav.push(Route.Emergency) }
            .padding(14.dp).semantics(mergeDescendants = true) {},
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Icon(icon("exclamationmark.triangle"), null, tint = Brand.amber, modifier = Modifier.size(22.dp))
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(a.title, style = T.subheadBold, color = Brand.text)
            Text(a.detail, style = T.caption, color = Brand.secondary)
        }
        Chevron()
    }
}

@Composable
private fun AlertMapCard(n: DataRow, area: AlertArea) {
    val nav = LocalNav.current
    Column(Modifier.fillMaxWidth().card(14.dp).clickable { nav.push(Route.Emergency) }.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(n.string("title") ?: "", style = T.subheadBold, color = Brand.text)
        n.string("source")?.let { Text(it, style = T.caption, color = Brand.secondary) }
        AlertMap(area, Modifier.fillMaxWidth().height(180.dp))
    }
}

@Composable
private fun LeadEditorialCard(utilities: UtilityLookup?, activeTown: String?, activeNotices: List<DataRow>) {
    val store = LocalStore.current
    val nav = LocalNav.current
    val now = Outdoors.forecast(store.rows["beach-conditions"] ?: emptyList()).firstOrNull()
    val flag = now?.string("flag_color")
    val risk = now?.string("rip_current_risk") ?: "Low"
    val surf = now?.string("surf_height") ?: "1 to 2 ft"
    val water = (now?.string("water_temperature") ?: "66 degrees").replace(" degrees", "°F")
    val nextM = Meeting.upcoming(store.meetings).firstOrNull()
    val restaurantCount = store.catalog?.datasets?.firstOrNull { it.id == "restaurants" }?.rows ?: 875

    val kicker = store.home?.let { "TODAY NEAR ${it.display.uppercase()}" } ?: "TODAY IN BAY COUNTY"
    val headline = when {
        activeNotices.isNotEmpty() -> {
            val raw = activeNotices.first().string("title") ?: "Active notice in Bay County."
            if (raw.length > 68) "${activeNotices.size} active notice${if (activeNotices.size == 1) "" else "s"} in Bay County." else raw
        }
        flag == "Double red" || flag == "Red" -> "$flag beach flag today."
        else -> "Quiet weather & clear water today."
    }
    val summary = buildList {
        add("$risk rip current risk at the beach")
        if (activeNotices.isEmpty()) add("zero active local alerts")
        nextM?.start?.let { add("${nextM.boardName} meets ${Dates.format(it, "EEE h:mm a")}") }
    }.joinToString(", ") + "."

    Column(Modifier.fillMaxWidth().card(16.dp).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(kicker, style = T.monoEyebrow, color = Brand.salmon, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            CivicPill(activeTown ?: "Bay County", Brand.good)
        }
        Text(headline, style = T.serifLead, color = Brand.text)
        Text(summary, style = T.subhead, color = Brand.secondary)
        Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            val boxShape = RoundedCornerShape(11.dp)
            Column(
                Modifier.weight(1f).fillMaxHeight().clip(boxShape).background(Brand.canvas, boxShape)
                    .border(1.dp, Brand.hairline, boxShape).clickable { nav.push(Route.Beaches) }.padding(11.dp),
                verticalArrangement = Arrangement.spacedBy(3.dp),
            ) {
                Text("BEACH SURF", style = T.monoEyebrow.copy(fontSize = 9.5.sp), color = Brand.secondary)
                Text(surf, style = T.serifTitle.copy(fontSize = 16.sp), color = Brand.text, maxLines = 1)
                Text("$water · $risk risk", style = T.caption, color = Brand.secondary, maxLines = 1)
            }
            Column(
                Modifier.weight(1f).fillMaxHeight().clip(boxShape).background(Brand.canvas, boxShape)
                    .border(1.dp, Brand.hairline, boxShape).clickable { nav.push(Route.Restaurants) }.padding(11.dp),
                verticalArrangement = Arrangement.spacedBy(3.dp),
            ) {
                Text("DINING INSPECTIONS", style = T.monoEyebrow.copy(fontSize = 9.5.sp), color = Brand.secondary)
                Text("${Format.number(restaurantCount.toDouble())} Spots", style = T.serifTitle.copy(fontSize = 16.sp), color = Brand.text, maxLines = 1)
                Text("Updated daily", style = T.caption, color = Brand.secondary, maxLines = 1)
            }
        }
    }
}

@Composable
private fun TenureLeadCard(utilities: UtilityLookup?) {
    val store = LocalStore.current
    val nav = LocalNav.current
    if (LocalTenure == HomeTiles.Tenure.RENT) {
        val n = utilities?.services?.size ?: 0
        val trashDay = utilities?.pickup?.firstOrNull { it.service == "garbage" }?.days ?: utilities?.pickup?.firstOrNull()?.days ?: "Schedule"
        Column(
            Modifier.fillMaxWidth().card(16.dp).clickable { nav.push(Route.Utilities(store.home)) }.padding(16.dp).testTag("tile-utilities"),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("UTILITIES & TRASH DAY", style = T.monoEyebrow, color = Brand.good, modifier = Modifier.weight(1f))
                CivicPill(trashDay.split(",").first().trim(), Brand.good)
                CivicIcon(CivicIconKind.HOME, size = 18.dp)
            }
            Text(utilities?.areaName ?: "Your water, power & pickup schedule", style = T.serifLead, color = Brand.text)
            Text(
                if (n > 0) "Who provides each of $n local services at your address, plus holiday trash dates."
                else "Look up water, power, gas and garbage providers for any street.",
                style = T.subhead, color = Brand.secondary,
            )
        }
        return
    }
    val m = store.taxModel ?: return
    val d = HomeTiles.taxDistrict(m, utilities, store.savedDistrict) ?: return
    val est = TaxCalculator.estimate(m, d, HomeTiles.SAMPLE_VALUE, true)
    val latest = m.latest
    val gname: (String) -> String = { g -> if (g == "city") TaxCalculator.cityName(m, d) else m.groupName(g) }

    Column(
        Modifier.fillMaxWidth().card(16.dp).clickable { nav.push(Route.TaxBill(d.id)) }.padding(16.dp).testTag("tile-tax"),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("YOUR 2026 PROPERTY TAX", style = T.monoEyebrow, color = Brand.salmon, modifier = Modifier.weight(1f))
            CivicPill("${Format.number(d.total[latest])} mills", Brand.secondary)
            CivicIcon(CivicIconKind.TAX, size = 18.dp)
        }
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.Bottom) {
            Text(Format.money(est.total), style = T.bigNumber.copy(fontSize = 30.sp, lineHeight = 34.sp), color = Brand.text, modifier = Modifier.weight(1f))
            Text("${Format.money(est.total / 12.0)}/mo · Homestead on", style = T.caption, color = Brand.secondary)
        }
        StackBar(est.byGroup.map { Triple(gname(it.group), it.amount, taxColor(it.group)) })
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            for (g in est.byGroup.take(3)) {
                val pct = if (est.total > 0) Math.round(g.amount / est.total * 100.0).toInt() else 0
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text("$pct%", style = T.caption.copy(fontWeight = FontWeight.Bold), color = Brand.text)
                    Text(gname(g.group), style = T.caption, color = Brand.secondary, maxLines = 1)
                }
            }
        }
    }
}

@Composable
private fun CalmTodayCard(utilities: UtilityLookup?, activeNotices: List<DataRow>) {
    val store = LocalStore.current
    val nav = LocalNav.current
    val now = Outdoors.forecast(store.rows["beach-conditions"] ?: emptyList()).firstOrNull()
    val flag = now?.string("flag_color") ?: "Green"
    val risk = now?.string("rip_current_risk") ?: "Low"
    val water = (now?.string("water_temperature") ?: "66 degrees").replace(" degrees", "°F")
    val kicker = store.home?.let { "1 · TODAY NEAR ${it.display.uppercase()}" } ?: "1 · TODAY IN BAY COUNTY"
    val headline = when {
        activeNotices.isNotEmpty() -> {
            val raw = activeNotices.first().string("title") ?: "Active notice in Bay County."
            if (raw.length > 68) "${activeNotices.size} active notice${if (activeNotices.size == 1) "" else "s"} in Bay County." else raw
        }
        flag == "Double red" || flag == "Red" -> "$flag beach flag today."
        else -> "Quiet weather & clear water today."
    }
    val trashDay = utilities?.pickup?.firstOrNull { it.service == "garbage" }?.days ?: utilities?.pickup?.firstOrNull()?.days
    val summary = "$flag beach flag · $risk rip current risk · " +
        (if (activeNotices.isEmpty()) "Zero active alerts" else "${activeNotices.size} active alerts") +
        (trashDay?.let { " · Next trash ${it.split(",").first().trim()}." } ?: ".")
    val shape = RoundedCornerShape(16.dp)
    Column(
        Modifier
            .fillMaxWidth()
            .clip(shape)
            .background(Brand.surface, shape)
            .border(1.5.dp, Brand.navy.copy(alpha = 0.72f), shape)
            .clickable { nav.push(if (activeNotices.isEmpty()) Route.Beaches else Route.Emergency) }
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(kicker, style = T.monoEyebrow, color = Brand.good, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            CivicIcon(CivicIconKind.BEACH, size = 18.dp)
        }
        Text(headline, style = T.serifLead, color = Brand.text)
        Text(summary, style = T.subhead, color = Brand.secondary)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            CivicPill("$flag Flag · $water", Brand.good)
            CivicPill(if (activeNotices.isEmpty()) "0 Alerts" else "${activeNotices.size} Alerts", if (activeNotices.isEmpty()) Brand.secondary else Brand.salmon)
        }
    }
}

@Composable
private fun GoingOutGrid() {
    val store = LocalStore.current
    val nav = LocalNav.current
    val restaurantCount = store.catalog?.datasets?.firstOrNull { it.id == "restaurants" }?.rows ?: 1445
    val eventRows = store.rows[Events.DATASET] ?: emptyList()
    val pickCount = TodayBrief.weekendEvents(eventRows, Events.todayKey()).ifEmpty { Events.featured(eventRows, Events.todayKey(), Events.plusDays(21)).take(4) }.size
    Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Column(
            Modifier.weight(1f).fillMaxHeight().card(15.dp).clickable { nav.push(Route.Restaurants) }.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            CivicIconBadge(CivicIconKind.DINING)
            Text("Restaurants", style = T.subheadBold, color = Brand.text)
            Text("${Format.number(restaurantCount.toDouble())} kitchens & scores", style = T.caption, color = Brand.secondary, maxLines = 2)
        }
        Column(
            Modifier.weight(1f).fillMaxHeight().card(15.dp).clickable { nav.push(Route.Events) }.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            CivicIconBadge(CivicIconKind.EVENTS)
            Text("This Weekend", style = T.subheadBold, color = Brand.text)
            Text(if (pickCount > 0) "$pickCount local events & markets" else "Local festivals & calendars", style = T.caption, color = Brand.secondary, maxLines = 2)
        }
    }
}

@Composable
private fun CalmAskCard(onAskTab: () -> Unit) {
    val nav = LocalNav.current
    val boxShape = RoundedCornerShape(12.dp)
    Column(Modifier.fillMaxWidth().card(16.dp).padding(15.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("4 · NEED SOMETHING ELSE?", style = T.monoEyebrow, color = Brand.salmon)
        Row(
            Modifier
                .fillMaxWidth()
                .height(44.dp)
                .clip(boxShape)
                .background(Brand.canvas, boxShape)
                .border(1.5.dp, Brand.navy.copy(alpha = 0.75f), boxShape)
                .clickable(onClick = onAskTab)
                .padding(horizontal = 13.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            CivicIcon(CivicIconKind.SEARCH, size = 16.dp)
            Text("Ask anything about Bay County...", style = T.subhead, color = Brand.secondary, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(
                Modifier.clip(CircleShape).background(Brand.sunken, CircleShape).clickable { nav.push(Route.Beaches) }.padding(horizontal = 11.dp, vertical = 7.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                CivicIcon(CivicIconKind.BEACH, size = 14.dp)
                Text("Beach safety", style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.text)
            }
            Row(
                Modifier.clip(CircleShape).background(Brand.sunken, CircleShape).clickable { nav.push(Route.Meetings) }.padding(horizontal = 11.dp, vertical = 7.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                CivicIcon(CivicIconKind.MEETINGS, size = 14.dp)
                Text("Next meeting", style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.text)
            }
        }
    }
}

@Composable
private fun ConciergeRows() {
    val store = LocalStore.current
    val nav = LocalNav.current
    val nextM = Meeting.upcoming(store.meetings).firstOrNull()
    val restaurantCount = store.catalog?.datasets?.firstOrNull { it.id == "restaurants" }?.rows ?: 875
    val dayShort = nextM?.start?.let { Dates.format(it, "EEE").uppercase() } ?: "MEET"
    val dayNum = nextM?.start?.let { Dates.format(it, "d") } ?: "—"
    val meetingDetail = buildList {
        if (nextM?.hasTime == true) nextM.start?.let { add(Dates.format(it, "h:mm a")) }
        add(if ((nextM?.moneyTotal ?: 0.0) > 0) Format.compactMoney(nextM!!.moneyTotal) else "Agenda & minutes")
    }.joinToString(" · ")

    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(
            Modifier.fillMaxWidth().card(14.dp).clickable { nav.push(Route.Restaurants) }.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Box(Modifier.size(40.dp).background(Brand.good.copy(alpha = 0.13f), RoundedCornerShape(10.dp)), contentAlignment = Alignment.Center) {
                Text("$restaurantCount", style = T.monoData.copy(fontSize = 11.sp), color = Brand.good, maxLines = 1)
            }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text("Check a restaurant before you go", style = T.subheadBold, color = Brand.text)
                Text("State health inspections, warnings & closures", style = T.caption, color = Brand.secondary)
            }
            Box(Modifier.size(28.dp).background(Brand.sunken, CircleShape), contentAlignment = Alignment.Center) {
                Icon(icon("arrow.right"), null, tint = Brand.text, modifier = Modifier.size(14.dp))
            }
        }

        Row(
            Modifier.fillMaxWidth().card(14.dp).clickable { nav.push(nextM?.let { Route.MeetingDetail(it.id) } ?: Route.Meetings) }.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Column(
                Modifier.size(40.dp, 42.dp).background(Brand.sunken, RoundedCornerShape(10.dp)).border(1.dp, Brand.hairline, RoundedCornerShape(10.dp)),
                horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center,
            ) {
                Text(dayShort, style = T.monoEyebrow.copy(fontSize = 9.sp), color = Brand.salmon)
                Text(dayNum, style = T.serifTitle.copy(fontSize = 16.sp), color = Brand.text)
            }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(nextM?.boardName ?: "Upcoming public meetings", style = T.subheadBold, color = Brand.text, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text(meetingDetail, style = T.caption, color = Brand.secondary, maxLines = 1)
            }
            Box(Modifier.size(28.dp).background(Brand.sunken, CircleShape), contentAlignment = Alignment.Center) {
                Icon(icon("arrow.right"), null, tint = Brand.text, modifier = Modifier.size(14.dp))
            }
        }
    }
}

@Composable
private fun WeekendSection() {
    val store = LocalStore.current
    val nav = LocalNav.current
    val rows = store.rows[Events.DATASET] ?: return
    val today = Events.todayKey()
    fun pick(rs: List<DataRow>): Pair<Boolean, List<DataRow>> {
        val w = TodayBrief.weekendEvents(rs, today)
        return if (w.isEmpty()) false to Events.featured(rs, today, Events.plusDays(21)).take(4) else true to w
    }
    val town = Account.me?.home?.town
    val mine = town?.let { t -> pick(rows.filter { it.string("town") == t }) }
    val elsewhere = town != null && mine?.second?.isEmpty() == true
    val (isWeekend, picks) = mine?.takeIf { it.second.isNotEmpty() } ?: pick(rows)
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        SectionHeader((if (isWeekend) "This weekend" else "Coming up") + (if (town != null && !elsewhere) " in $town" else ""), "All events") { nav.push(Route.Events) }
        if (elsewhere) Text("Nothing listed in $town yet. Here's the rest of Bay County.", style = T.subhead, color = Brand.secondary)
        if (picks.isEmpty()) {
            Text("Nothing listed yet.", style = T.subhead, color = Brand.secondary, modifier = Modifier.fillMaxWidth().card(14.dp).padding(14.dp))
        } else {
            CardList {
                picks.forEachIndexed { i, r ->
                    WeekendEventRow(r)
                    if (i < picks.lastIndex) RowDivider(74.dp)
                }
            }
        }
    }
}

private val weekdayShort = DateTimeFormatter.ofPattern("EEE", Locale.US)

@Composable
private fun WeekendEventRow(r: DataRow) {
    val opener = rememberOpener()
    val day = runCatching { LocalDate.parse((r.string("starts") ?: "").take(10)) }.getOrNull()
    val c = if (r.string("category") != "Library") Brand.salmon else Brand.navy
    Row(
        Modifier.fillMaxWidth().clickable { opener.open(r.url("url")) }.padding(horizontal = 14.dp, vertical = 11.dp).semantics(mergeDescendants = true) {},
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Column(Modifier.size(46.dp, 50.dp).background(c.copy(alpha = 0.12f), RoundedCornerShape(12.dp)), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
            Text(day?.format(weekdayShort)?.uppercase() ?: "", style = T.caption2.copy(fontWeight = FontWeight.Bold), color = c)
            Text(day?.dayOfMonth?.toString() ?: "", style = T.number.copy(fontWeight = FontWeight.SemiBold), color = c)
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(r.string("title") ?: "", style = T.subheadBold, color = Brand.text)
            val time = Events.time(r).takeIf { it != "All day" }
            Text(listOfNotNull(time, r.string("venue"), r.string("town")).joinToString(" · "), style = T.caption, color = Brand.secondary)
        }
        Chevron()
    }
}

@Composable
fun SearchField(onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().height(46.dp).card(14.dp).clickable(onClick = onClick).padding(horizontal = 14.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Icon(icon("magnifyingglass"), null, tint = Brand.secondary)
        Text("Search people, contracts, votes", style = T.body, color = Brand.secondary)
    }
}

@Composable
private fun AddressCard(onSetup: () -> Unit) {
    val store = LocalStore.current
    val nav = LocalNav.current
    val home = store.home
    CardList {
        if (home != null) {
            AddressCardRow("house.fill", "My Address", home.display, "Tax estimate, representatives, schools, flood zone") { nav.push(Route.Address(home)) }
            RowDivider(62.dp)
            Row(
                Modifier.fillMaxWidth().clickable { nav.push(Route.MyAddress) }.padding(horizontal = 14.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Icon(icon("magnifyingglass"), null, tint = Brand.navy, modifier = Modifier.size(18.dp))
                Text("Look up another address", style = T.subhead.copy(fontWeight = FontWeight.Medium), color = Brand.navy)
            }
            RowDivider()
            Row(
                Modifier.fillMaxWidth().clickable(onClick = onSetup).padding(horizontal = 14.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text("Own or rent", style = T.subhead.copy(fontWeight = FontWeight.Medium), color = Brand.text, modifier = Modifier.weight(1f))
                Text(store.tenure?.takeIf { it != HomeTiles.Tenure.UNSET }?.label ?: "Not set", style = T.subhead, color = Brand.secondary)
                Chevron()
            }
        } else {
            AddressCardRow("mappin.and.ellipse", "My Address", "What applies to your address?",
                "Trash day, who represents you, schools, flood and evacuation zones", onSetup)
        }
    }
}

@Composable
private fun AddressCardRow(symbol: String, eyebrow: String, title: String, detail: String, onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clickable(onClick = onClick).padding(14.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Box(Modifier.size(36.dp).background(Brand.navy.copy(alpha = 0.1f), RoundedCornerShape(10.dp)), contentAlignment = Alignment.Center) {
            Icon(icon(symbol), null, tint = Brand.navy, modifier = Modifier.size(20.dp))
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(eyebrow, style = T.caption, color = Brand.secondary)
            Text(title, style = T.headline, color = Brand.text)
            Text(detail, style = T.caption, color = Brand.secondary)
        }
        Chevron()
    }
}

@Composable
fun TodayMeetingRow(meeting: Meeting, showDay: Boolean = false) {
    val place = meeting.location?.let { loc -> loc.split(" - ").first().split(",").first().trim() }
    val day = if (showDay) meeting.start?.let { Dates.format(it, "EEE, MMM d") } else null
    val time = if (meeting.hasTime) meeting.start?.let { Dates.format(it, "h:mm a") } else if (showDay) null else "Time not posted"
    Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min).padding(horizontal = 14.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        GovBadge(meeting.govID)
        Column(Modifier.weight(1f)) {
            Text(meeting.boardName, style = T.subheadBold, color = Brand.text, maxLines = 1)
            Text(listOfNotNull(day, time, place).joinToString(" · "), style = T.caption, color = Brand.secondary, maxLines = 1)
        }
        if (meeting.moneyTotal > 0) {
            Text(
                Format.compactMoney(meeting.moneyTotal), style = T.caption.copy(fontWeight = FontWeight.Bold), color = Brand.good,
                modifier = Modifier.background(Brand.good.copy(alpha = 0.14f), CircleShape).padding(horizontal = 8.dp, vertical = 4.dp),
            )
        } else if (meeting.isExpected) Badge("Expected", Brand.amber)
        Chevron()
    }
}

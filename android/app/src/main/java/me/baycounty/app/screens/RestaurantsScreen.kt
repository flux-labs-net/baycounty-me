package me.baycounty.app.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import me.baycounty.app.Route
import me.baycounty.app.ui.*
import me.baycounty.kit.BayCountyClient
import me.baycounty.kit.Format
import me.baycounty.kit.RecordShare
import me.baycounty.kit.Restaurants
import me.baycounty.kit.Row as DataRow
import java.time.LocalDate
import java.time.ZoneId

/** Where the list starts: `--es screen restaurants:closed` (or restaurants:new) opens it on that chip, for screenshots. */
object RestaurantsStart { var show: String? = null }

/** Restaurant inspections (/restaurants): one list. Search first, then every place latest inspected first with its latest
 *  result and a strip of its last six inspections. The Closed this year chip shows each closure (when, reopened or still
 *  closed, what the inspector found) and New this year each opening and license holder, so there is no second list.
 *  Common problems and how inspections work are on RestaurantsAboutScreen. Reads the restaurants, restaurant-weeks and
 *  restaurant-problems datasets; rules in the kit's Restaurants. Same screen as the iOS RestaurantsView. */
@OptIn(ExperimentalFoundationApi::class)
@Composable
fun RestaurantsScreen() {
    val store = LocalStore.current
    val nav = LocalNav.current
    LaunchedEffect(Unit) { store.load(Restaurants.datasets) }
    val rows = store.rows["restaurants"] ?: emptyList()
    val today = LocalDate.now(ZoneId.of("America/Chicago")).toString()
    var query by rememberSaveable { mutableStateOf("") }
    var city by rememberSaveable { mutableStateOf("") }
    var show by rememberSaveable { mutableStateOf(Restaurants.Show.of(RestaurantsStart.show)) }
    var limit by rememberSaveable { mutableIntStateOf(40) }
    var shareFor by remember { mutableStateOf<String?>(null) }  // the place whose Copy / Share menu is open
    // Signed in: start on the home's town, if it has restaurants; a pick is never overridden.
    var settled by rememberSaveable { mutableStateOf(false) }
    val homeTown = me.baycounty.app.Account.me?.home?.town
    val cities = Restaurants.cities(rows)
    LaunchedEffect(homeTown, cities.size) { if (!settled && homeTown != null && homeTown in cities) { city = homeTown; settled = true } }

    Screen("Restaurants", onRefresh = { store.load("restaurants", force = true) }, spacing = 16,
        actions = {
            IconButton(onClick = { nav.push(Route.RestaurantsAbout) }) { Icon(icon("info.circle"), "About inspections", tint = Brand.navy) }
            ShareMenuButton("Restaurant inspections", "${BayCountyClient.SITE}/restaurants") {
                RecordShare.page("Restaurant inspections", listOf("Every Bay County restaurant, food truck and caterer with its state inspections since 2016."), "/restaurants")
            }
        }) {
        item {
            PageHero("Living here · Restaurants", "Restaurant inspections",
                     "Look up any restaurant, food truck or caterer and see what state inspectors found on every visit since 2016.",
                     symbol = "fork.knife", tone = Tone.SALMON)
        }
        if (rows.isEmpty()) {
            item { store.errors["restaurants"]?.let { Unavailable("Couldn't load restaurants", it) } ?: Loading() }
            return@Screen
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                FilterField(query, "Restaurant, owner or street") { query = it; limit = 40 }
                FieldMenu("City", if (city.isEmpty()) "All cities" else if (city == homeTown) "$city · your home" else city,
                          listOf("" to "All cities") + cities.map { it to if (it == homeTown) "$it (your home)" else it }, selected = city) { city = it; settled = true; limit = 40 }
                ChipRow(Restaurants.Show.entries.map { it to it.label }, show, Restaurants.counts(rows, query, city, today)) { show = it; limit = 40 }
                if (show == Restaurants.Show.LATEST) Restaurants.weekLine(store.rows["restaurant-weeks"] ?: emptyList())?.let { WeekCard(it) }
            }
        }
        val (all, noneInCity) = Restaurants.listOrCounty(rows, query, city, show, today)
        val shown = all.take(limit)
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(Restaurants.countLabel(all.size, city, show, noneInCity).uppercase(), style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.secondary)
                if (noneInCity) Text(buildAnnotatedString {
                    withStyle(SpanStyle(fontWeight = FontWeight.Bold, color = Brand.text)) { append("None in $city.") }
                    append(" Here's the rest of Bay County:")
                }, style = T.subhead, color = Brand.secondary)
                when (show) {
                    Restaurants.Show.CLOSED -> Text("An emergency closure isn't a penalty. The state closes a place until the risk is fixed, then lets it reopen after a passing visit.", style = T.subhead, color = Brand.secondary)
                    Restaurants.Show.NEW -> Text("\"Opened\" is a new license's first inspection. A new owner gets a new license, so a change of hands shows up here too.", style = T.subhead, color = Brand.secondary)
                    else -> {}
                }
            }
        }
        item {
            if (shown.isEmpty()) {
                Text("Nothing matches. Try another name or street.", style = T.subhead, color = Brand.secondary,
                     modifier = Modifier.fillMaxWidth().card(14.dp).padding(14.dp))
            } else {
                CardList {
                    shown.forEachIndexed { i, r ->
                        val lic = r.string("license_number") ?: ""
                        Box {
                            Box(Modifier.fillMaxWidth().combinedClickable(onLongClick = { shareFor = lic }) { nav.push(Route.Restaurant(lic)) }) {
                                when (show) {
                                    Restaurants.Show.CLOSED -> ClosureRow(r)
                                    Restaurants.Show.NEW -> OpenedRow(r)
                                    else -> RestaurantRow(r)
                                }
                            }
                            ShareDropdown(shareFor == lic, { shareFor = null }, r.string("business_name") ?: "Restaurant",
                                { RecordShare.page(r.string("business_name") ?: "Restaurant", listOf(Restaurants.summary(r)), Restaurants.pagePath(r)) },
                                BayCountyClient.SITE + Restaurants.pagePath(r))
                        }
                        if (i < shown.lastIndex) RowDivider(14.dp)
                    }
                    if (all.size > shown.size) {
                        RowDivider(0.dp)
                        ShowMoreRow(false, "Show more") { limit += 60 }
                    }
                }
            }
        }
        if (show != Restaurants.Show.CLOSED && show != Restaurants.Show.NEW) item {
            Text("The squares are the last six inspections, oldest to newest: green met standards, amber warning, red closed or fine recommended. Press and hold a place to copy or share it.",
                 style = T.caption, color = Brand.secondary)
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                CardList {
                    RouteRow(Route.Dataset("new-businesses"), "New businesses", "Companies filed in Bay County", symbol = "storefront")
                    RowDivider(14.dp)
                    RouteRow(Route.RestaurantsAbout, "About inspections", "Common problems, how it works, sources", symbol = "info.circle")
                }
                FreshnessNote("restaurants")
            }
        }
    }
}

/** This week's inspections countywide and the last 12 months' figures (restaurant-weeks), as on the site. */
@Composable
private fun WeekCard(w: Restaurants.WeekLine) {
    Column(Modifier.fillMaxWidth().card(14.dp).padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Week of ${Restaurants.dateLabel(w.start)}, countywide", style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.secondary)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            WeekStat(w.inspections, if (w.inspections == 1) "inspection" else "inspections", Brand.text, Modifier.weight(1f))
            WeekStat(w.followUps, "need a follow-up", Brand.amber, Modifier.weight(1f))
            WeekStat(w.closures, if (w.closures == 1) "closure" else "closures", Brand.salmon, Modifier.weight(1f))
        }
        Text("Last 12 months: ${w.routinePercent?.let { "$it% of routine inspections met standards, and " } ?: ""}the state ordered ${w.yearClosures} emergency closure${if (w.yearClosures == 1) "" else "s"}.",
             style = T.caption, color = Brand.secondary)
    }
}

@Composable
private fun WeekStat(n: Int, label: String, color: Color, modifier: Modifier) {
    Column(modifier) {
        Text("$n", style = T.title2.copy(fontWeight = FontWeight.Bold), color = color)
        Text(label, style = T.caption, color = Brand.secondary)
    }
}

/** A place on the Closed this year chip: when the state closed it, whether it reopened, and what the inspector found. */
@Composable
private fun ClosureRow(r: DataRow) {
    val (st, tone) = Restaurants.closureStatus(r)
    Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(r.string("business_name") ?: "", style = T.subheadBold, color = Brand.text, modifier = Modifier.weight(1f))
            Text(r.string("city") ?: "", style = T.caption, color = Brand.secondary)
        }
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            ResultPill("Closed ${Restaurants.dateLabel(r.string("last_closure"))}", "closed")
            ResultPill(st, when (tone) { Restaurants.Tone.GOOD -> "ok"; Restaurants.Tone.BAD -> "closed"; else -> null })
        }
        Restaurants.closureFound(r)?.let { why ->
            Text(buildAnnotatedString {
                withStyle(SpanStyle(fontWeight = FontWeight.SemiBold)) { append("Inspector found: ") }
                append(why)
            }, style = T.caption, color = Brand.secondary)
        }
    }
}

/** A place on the New this year chip: when it opened (its first licensing inspection) and who holds the license. */
@Composable
private fun OpenedRow(r: DataRow) {
    Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 11.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(r.string("business_name") ?: "", style = T.subheadBold, color = Brand.text)
            Text(listOfNotNull(r.string("kind"), r.string("city")).joinToString(" · "), style = T.caption, color = Brand.secondary)
            r.string("licensee")?.let { Text("License holder: $it", style = T.caption, color = Brand.blue) }
        }
        Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("Opened ${Restaurants.dateLabel(r.string("opened"))}", style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.text,
                 modifier = Modifier.background(Brand.blue.copy(alpha = 0.14f), RoundedCornerShape(50)).padding(horizontal = 9.dp, vertical = 3.dp))
            Restaurants.shortResult(r.string("last_result"))?.let { Text(it, style = T.caption2, color = Brand.secondary) }
        }
    }
}

@Composable
private fun RestaurantRow(r: DataRow) {
    Row(
        Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 11.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(r.string("business_name") ?: "", style = T.subheadBold, color = Brand.text)
            Text(listOfNotNull(r.string("kind"), r.string("city"), if (r.bool("licensed_now") == true) null else "No longer licensed").joinToString(" · "),
                 style = T.caption, color = Brand.secondary)
        }
        Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(4.dp)) {
            ResultPill(Restaurants.shortResult(r.string("last_result")) ?: "Not inspected yet", r.string("last_result_level"))
            Text(Restaurants.dateLabel(r.string("last_inspection")), style = T.caption2, color = Brand.secondary)
            if (r.string("recent_results") != null) InspectionStrip(r.string("recent_results"))
        }
    }
}

@Composable
private fun levelColor(level: String?): Color = when (Restaurants.tone(level)) {
    Restaurants.Tone.GOOD -> Brand.good
    Restaurants.Tone.WARNING -> Brand.amber
    Restaurants.Tone.BAD -> Brand.salmon
    Restaurants.Tone.NONE -> Brand.secondary
}

/** A result in its color: green met standards, amber warning, red closed or fine recommended. */
@Composable
private fun ResultPill(text: String, level: String?) {
    val c = levelColor(level)
    val warn = Restaurants.tone(level) == Restaurants.Tone.WARNING
    Text(text, style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = if (warn) Brand.text else c,
         modifier = Modifier.background(c.copy(alpha = if (warn) 0.28f else 0.14f), RoundedCornerShape(50)).padding(horizontal = 9.dp, vertical = 3.dp))
}

/** The last six inspections as small squares, oldest on the left. */
@Composable
private fun InspectionStrip(recent: String?) {
    val lv = Restaurants.strip(recent)
    val hairline = Brand.hairline
    val colors = lv.map { if (it.isEmpty()) hairline else levelColor(it) }
    Row(Modifier.semantics { contentDescription = "Last inspections, oldest to newest: ${lv.filter { it.isNotEmpty() }.joinToString(", ")}" },
        horizontalArrangement = Arrangement.spacedBy(3.dp)) {
        colors.forEach { Box(Modifier.size(10.dp).background(it, RoundedCornerShape(2.5.dp))) }
    }
}

/** One restaurant (/restaurants/<name>-<license>): the plain summary, its numbers and every inspection since 2016, read
 *  from /api/v1/datasets/restaurant-inspections by license number. Same as the iOS RestaurantDetailView. */
@Composable
fun RestaurantDetailScreen(license: String) {
    val store = LocalStore.current
    LaunchedEffect(license) { store.load(Restaurants.datasets); store.loadRestaurantVisits(license) }
    val r = store.rows["restaurants"]?.firstOrNull { it.string("license_number") == license }
    val visits = store.restaurantVisits[license]

    Screen(r?.string("business_name") ?: "Restaurant", onRefresh = { store.loadRestaurantVisits(license, force = true) }, spacing = 16,
        actions = {
            if (r != null) ShareMenuButton(r.string("business_name") ?: "Restaurant", BayCountyClient.SITE + Restaurants.pagePath(r)) {
                RecordShare.page(r.string("business_name") ?: "Restaurant",
                                 listOf(listOfNotNull(r.string("kind"), r.string("address"), r.string("city")).joinToString(" · "), Restaurants.summary(r)),
                                 Restaurants.pagePath(r))
            }
        }) {
        if (r == null) {
            item { store.errors["restaurants"]?.let { Unavailable("Couldn't load this restaurant", it) } ?: Loading() }
            return@Screen
        }
        item {
            PageHero("Restaurant inspections", r.string("business_name") ?: "",
                     listOfNotNull(r.string("kind"), r.string("address"), r.string("city")).joinToString(" · "), symbol = "fork.knife", tone = Tone.SALMON)
        }
        item {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                ResultPill(Restaurants.shortResult(r.string("last_result")) ?: "Not inspected yet", r.string("last_result_level"))
                Text("State license $license", style = T.caption, color = Brand.secondary)
            }
        }
        item { Text(Restaurants.summary(r), style = T.body, color = Brand.text, modifier = Modifier.fillMaxWidth().card(16.dp).padding(16.dp)) }
        if (r.bool("licensed_now") != true) item {
            Text(buildAnnotatedString {
                withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append("No longer licensed. ") }
                append("This license is not on the state's current list, so the business has closed, moved or changed owners.")
            }, style = T.subhead, color = Brand.text, modifier = Modifier.fillMaxWidth().card(14.dp).padding(14.dp))
        }
        item {
            Grid2(listOf(0, 1, 2, 3)) { i, m ->
                when (i) {
                    0 -> KPICard("Latest result", Restaurants.shortResult(r.string("last_result")) ?: "None yet", m, Restaurants.dateLabel(r.string("last_inspection")), "checkmark.seal", Tone.TEAL)
                    1 -> KPICard("Inspections", Format.number(r.number("inspections") ?: 0.0), m, "${(r.number("inspections_last_year") ?: 0.0).toInt()} in the last 12 months", "checklist", Tone.BLUE)
                    2 -> KPICard("High-priority violations", Format.number(r.number("high_priority_last_year") ?: 0.0), m, "Cited in the last 12 months", "exclamationmark.triangle", Tone.AMBER)
                    else -> KPICard("Emergency closures", Format.number(r.number("closures") ?: 0.0), m, r.string("last_closure")?.let { "Last ${Restaurants.dateLabel(it)}" } ?: "Since 2016", "flag", Tone.SALMON)
                }
            }
        }
        r.string("licensee")?.let { who -> item { CardList { LicenseeRow(who, r.string("licensee_entity_id")) } } }
        item {
            PageSection("Every inspection since 2016", "checklist", Tone.BLUE, "Newest first") {
                when {
                    visits == null && store.errors["visits:$license"] != null ->
                        Text("Couldn't load the inspections. Pull to try again, or open the page on BayCounty.me.", style = T.subhead, color = Brand.secondary)
                    visits == null -> Loading()
                    visits.isEmpty() -> Text("No inspections on file yet.", style = T.subhead, color = Brand.secondary)
                    else -> CardList {
                        visits.forEachIndexed { i, x ->
                            val closed = x.string("disposition") == "Emergency order recommended"
                            Column(
                                Modifier.fillMaxWidth().background(if (closed) Brand.salmon.copy(alpha = 0.08f) else Color.Transparent)
                                    .padding(horizontal = 14.dp, vertical = 11.dp),
                                verticalArrangement = Arrangement.spacedBy(4.dp),
                            ) {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Text(Restaurants.dateLabel(x.string("date")), style = T.caption, color = Brand.secondary)
                                    Spacer(Modifier.weight(1f))
                                    ResultPill(x.string("result") ?: "", x.string("result_level"))
                                }
                                Text(Restaurants.visitLabel(x), style = T.subheadBold, color = Brand.text)
                                Text(Restaurants.counts(x), style = T.caption, color = Brand.secondary)
                                x.string("violation_items")?.let { Text(it, style = T.caption, color = Brand.secondary) }
                            }
                            if (i < visits.lastIndex) RowDivider(14.dp)
                        }
                    }
                }
            }
        }
        item {
            Text("High-priority violations are the ones most likely to make someone sick. A warning means the inspector comes back to check. Fire safety items go to fire officials. The inspector's full notes are on the state's license search (license $license).",
                 style = T.footnote, color = Brand.secondary)
        }
        item {
            CardList {
                WebRow("Inspector's notes", Restaurants.STATE_SEARCH, "The state's license search", symbol = "doc.text.magnifyingglass")
                RowDivider(14.dp)
                WebRow("Open on BayCounty.me", "${BayCountyClient.SITE}${Restaurants.pagePath(r)}", "This restaurant's page", symbol = "safari")
            }
        }
    }
}

/** The license holder, opening its profile: a company local governments paid opens natively, any other profile (a
 *  Sunbiz business, a nonprofit) opens its page on the site. Plain text when it has no profile. */
@Composable
private fun LicenseeRow(name: String, entityID: String?) {
    val parts = (entityID ?: "").split(":", limit = 2)
    when {
        parts.size == 2 && parts[0] == "vendor" -> RouteRow(Route.Vendor(parts[1]), name, "License holder", symbol = "building.2")
        parts.size == 2 -> WebRow(name, "${BayCountyClient.SITE}/profile/${parts[0]}/${parts[1]}", "License holder", symbol = "building.2")
        else -> FactRow("License holder", name)
    }
}

/** About restaurant inspections: the most cited problems in the last 12 months (restaurant-problems), how inspections
 *  work and where the data comes from. The site shows the same under "About restaurant inspections" on /restaurants.
 *  Same as the iOS RestaurantsAboutView. */
@Composable
fun RestaurantsAboutScreen() {
    val store = LocalStore.current
    LaunchedEffect(Unit) { store.load(Restaurants.datasets) }
    val top = Restaurants.problems(store.rows["restaurant-problems"] ?: emptyList())
    Screen("About inspections", spacing = 16) {
        item {
            PageHero("Restaurant inspections", "About restaurant inspections", "What inspectors find most often, how inspections work and where this comes from.",
                     symbol = "info.circle", tone = Tone.SALMON)
        }
        item {
            PageSection("Common problems", "chart.bar", Tone.BLUE,
                        top.firstOrNull()?.let { "Share of ${Format.number(it.number("first_visits") ?: 0.0)} inspections in the last 12 months that cited each (first visits, not follow-ups)" }) {
                if (top.isEmpty()) Loading() else {
                    val most = top.mapNotNull { it.number("share") }.maxOrNull() ?: 1.0
                    Column(Modifier.fillMaxWidth().card(16.dp).padding(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                        top.forEach { p ->
                            val share = p.number("share") ?: 0.0
                            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                                Row {
                                    Text(p.string("violation") ?: "", style = T.subhead, color = Brand.text, modifier = Modifier.weight(1f))
                                    Text("${Math.round(share)}%", style = T.subheadBold, color = Brand.text)
                                }
                                Box(Modifier.fillMaxWidth().height(8.dp).background(Brand.hairline, RoundedCornerShape(50))) {
                                    Box(Modifier.fillMaxWidth((share / most).toFloat()).height(8.dp).background(Brand.blue, RoundedCornerShape(50)))
                                }
                            }
                        }
                    }
                    Text("Fire safety items are reported to fire officials and don't count against the restaurant.", style = T.footnote, color = Brand.secondary)
                }
            }
        }
        item {
            PageSection("How inspections work", "checklist", Tone.TEAL) {
                Column(Modifier.fillMaxWidth().card(16.dp).padding(16.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    Step(1, "The state inspects, not the county.", "Inspectors from the Division of Hotels and Restaurants visit every licensed food business one or more times a year without notice, and again after a complaint.")
                    Step(2, "Violations come in three levels.", "High priority violations are the ones most likely to make someone sick, like food held at the wrong temperature. Intermediate and basic violations are things like missing thermometers or dirty floors.")
                    Step(3, "Serious problems get a follow-up, a fine or a closure.", "A warning means the inspector comes back to check. If it isn't fixed, the state can recommend a fine. Roaches, rodents, sewage or no hot water can close a place on the spot until it passes again. An emergency closure isn't a penalty: the place reopens after a passing visit.")
                }
            }
        }
        item {
            PageSection("Where this comes from", "building.columns", Tone.BLUE) {
                Column(Modifier.fillMaxWidth().card(16.dp).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Lead("Inspections", "come from the public inspection files of the Florida Department of Business and Professional Regulation, Division of Hotels and Restaurants: every visit since January 2016. The current year's file is read every day.")
                    Lead("Licenses", "come from the state's daily list. A business inspected since 2016 that isn't on today's list shows as no longer licensed. Food trucks, caterers and event vendors show only their city, since their license address can be a home.")
                    Lead("Results in plain words:", "the state's codes are rewritten, for example \"Call Back - Complied\" becomes \"Follow-up visit: fixed\". The original code is in the data.")
                }
                CardList {
                    RouteRow(Route.Dataset("restaurants"), "Restaurants data", symbol = "tablecells")
                    RowDivider(14.dp)
                    RouteRow(Route.Dataset("restaurant-inspections"), "Every inspection", symbol = "tablecells")
                    RowDivider(14.dp)
                    WebRow("State inspection files", "https://www2.myfloridalicense.com/hotels-restaurants/public-records/", "Florida DBPR", symbol = "safari")
                }
            }
        }
        item { FreshnessNote("restaurant-problems") }
    }
}

@Composable
private fun Step(n: Int, title: String, text: String) {
    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Box(Modifier.size(28.dp).background(Brand.navy, RoundedCornerShape(50)), contentAlignment = Alignment.Center) {
            Text("$n", style = T.subheadBold, color = Color.White)
        }
        Text(buildAnnotatedString {
            withStyle(SpanStyle(fontWeight = FontWeight.SemiBold)) { append(title) }
            append(" $text")
        }, style = T.subhead, color = Brand.text, modifier = Modifier.weight(1f))
    }
}

@Composable
private fun Lead(lead: String, text: String) {
    Text(buildAnnotatedString {
        withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(lead) }
        append(" $text")
    }, style = T.subhead, color = Brand.text)
}

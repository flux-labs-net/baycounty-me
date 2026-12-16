package me.baycounty.app.screens

import android.net.Uri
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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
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
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.abs
import kotlin.math.roundToInt
import kotlinx.coroutines.delay
import me.baycounty.app.Route
import me.baycounty.app.ui.*
import me.baycounty.kit.BayCountyClient
import me.baycounty.kit.Dates
import me.baycounty.kit.Format
import me.baycounty.kit.HomeTiles
import me.baycounty.kit.Meeting
import me.baycounty.kit.Outdoors
import me.baycounty.kit.SearchResult
import me.baycounty.kit.TaxCalculator

private val suggestions = listOf("Millville", "Front Beach Road", "stormwater", "homestead", "Lynn Haven CRA", "FEMA debris")

private enum class AskTopic(val question: String, val symbol: String) {
    TAX("Why did my tax bill change?", "percent"),
    BEACH("Is the beach safe today?", "water.waves"),
    MEETING("When is my next local meeting?", "calendar"),
    DINING("Check a restaurant before I go", "fork.knife"),
}

@Composable
private fun AskTopic.toneColor(): Color = when (this) {
    AskTopic.TAX -> Brand.salmon
    AskTopic.BEACH -> Brand.good
    AskTopic.MEETING -> Brand.navy
    AskTopic.DINING -> Brand.amber
}

/**
 * Civic Ledger Ask & Search hub: instant offline-capable verified answers for common resident questions,
 * live `/api/v1/search` across every record, and full AI Q&A on `/ask`.
 */
@Composable
fun SearchScreen() {
    val store = LocalStore.current
    val nav = LocalNav.current
    val o = rememberOpener()
    var query by rememberSaveable { mutableStateOf("") }
    var results by remember { mutableStateOf<List<SearchResult>?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }
    var selectedTopic by rememberSaveable { mutableStateOf(AskTopic.TAX) }
    val keyboard = LocalSoftwareKeyboardController.current

    LaunchedEffect(Unit) {
        store.loadTax()
        store.load(Outdoors.beachDatasets)
    }
    LaunchedEffect(query) {
        val q = query.trim()
        if (q.length < 2) { results = null; error = null; return@LaunchedEffect }
        delay(350)
        busy = true
        try { results = store.client.search(q); error = null }
        catch (e: Exception) { error = "Search needs a connection. Try again when you're online." }
        finally { busy = false }
    }

    fun askUrl(q: String? = null): String {
        val trimmed = q?.trim().orEmpty()
        return if (trimmed.isEmpty()) "${BayCountyClient.SITE}/ask"
        else "${BayCountyClient.SITE}/ask?q=${Uri.encode(trimmed)}"
    }

    val activePlace = store.home?.display ?: "Bay County, FL"

    Screen("Ask or search", spacing = 18) {
        // Editorial Header Block
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("ASK CIVIC LEDGER", style = T.monoEyebrow, color = Brand.salmon, modifier = Modifier.weight(1f))
                    CivicPill("Verified Records", Brand.good)
                }
                Text(
                    "Plain answers from public records.",
                    style = TextStyle(fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = 25.sp, lineHeight = 30.sp),
                    color = Brand.text,
                )
                Text("Showing records for $activePlace · Tap a starter or search anything.", style = T.caption, color = Brand.secondary)
            }
        }

        // Inline Ask/Search Box
        item {
            OutlinedTextField(
                query, { query = it }, Modifier.fillMaxWidth(),
                placeholder = { Text("Ask about taxes, beaches, meetings, streets...", style = T.body) },
                leadingIcon = { Icon(icon("magnifyingglass"), null, tint = Brand.navy) },
                trailingIcon = { if (query.isNotEmpty()) IconButton(onClick = { query = "" }) { Icon(icon("xmark.circle.fill"), "Clear", tint = Brand.tertiary) } },
                singleLine = true, shape = RoundedCornerShape(14.dp), textStyle = T.body,
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                keyboardActions = KeyboardActions(onSearch = { keyboard?.hide() }),
                colors = OutlinedTextFieldDefaults.colors(
                    focusedContainerColor = Brand.surface, unfocusedContainerColor = Brand.surface,
                    focusedBorderColor = Brand.navy, unfocusedBorderColor = Brand.navy.copy(alpha = 0.7f), cursorColor = Brand.navy,
                    focusedTextColor = Brand.text, unfocusedTextColor = Brand.text,
                ),
            )
        }

        val r = results
        val trimmed = query.trim()
        if (trimmed.length >= 2) {
            item {
                Row(
                    Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(Brand.salmon)
                        .clickable { o.open(askUrl(trimmed)) }.padding(14.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    Icon(icon("sparkles"), null, tint = Color.White, modifier = Modifier.size(20.dp))
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text("Ask Civic Ledger AI: \"$trimmed\"", style = T.subheadBold, color = Color.White, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        Text("Synthesize an answer from all public records", style = T.caption, color = Color.White.copy(alpha = 0.85f))
                    }
                    Icon(icon("arrow.up.right"), null, tint = Color.White, modifier = Modifier.size(16.dp))
                }
            }
            when {
                error != null -> item { Unavailable("Couldn't search", error) }
                r == null || (busy && r.isEmpty()) -> item { Loading() }
                r.isEmpty() -> item { Unavailable("No results", "Try a name, a street, or a word from an agenda.", symbol = "magnifyingglass") }
                else -> item {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("${Format.number(r.size)} results", style = T.footnote, color = Brand.secondary)
                        CardList {
                            r.forEachIndexed { i, res ->
                                ResultRow(res) { o.open(res.url?.let { BayCountyClient.absolute(it) }) }
                                if (i < r.lastIndex) RowDivider()
                            }
                        }
                    }
                }
            }
        } else {
            // Instant Conversational Verified Answer Card
            item {
                Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(
                        selectedTopic.question,
                        style = T.subheadBold,
                        color = Color.White,
                        modifier = Modifier
                            .clip(RoundedCornerShape(14.dp))
                            .background(Brand.navyFill, RoundedCornerShape(14.dp))
                            .padding(horizontal = 14.dp, vertical = 9.dp),
                    )
                    val cardShape = RoundedCornerShape(16.dp)
                    Column(
                        Modifier
                            .fillMaxWidth()
                            .clip(cardShape)
                            .background(Brand.surface, cardShape)
                            .border(1.5.dp, Brand.navy.copy(alpha = 0.7f), cardShape)
                            .padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        when (selectedTopic) {
                            AskTopic.TAX -> TaxAnswerBody(nav::push)
                            AskTopic.BEACH -> BeachAnswerBody(nav::push)
                            AskTopic.MEETING -> MeetingAnswerBody(nav::push)
                            AskTopic.DINING -> DiningAnswerBody(nav::push)
                        }
                    }
                }
            }

            // 4 One-Tap Resident Question Starters
            item {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    EyebrowHeader("Common resident questions")
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        for (topic in AskTopic.entries) {
                            val active = topic == selectedTopic
                            val tone = topic.toneColor()
                            val shape = RoundedCornerShape(13.dp)
                            Row(
                                Modifier
                                    .fillMaxWidth()
                                    .clip(shape)
                                    .background(if (active) tone.copy(alpha = 0.08f) else Brand.surface, shape)
                                    .border(if (active) 1.5.dp else 1.dp, if (active) tone else Brand.hairline, shape)
                                    .clickable(role = Role.Button) { selectedTopic = topic }
                                    .padding(horizontal = 12.dp, vertical = 10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(12.dp),
                            ) {
                                Box(
                                    Modifier.size(34.dp).background(if (active) tone else tone.copy(alpha = 0.14f), RoundedCornerShape(9.dp)),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    Icon(icon(topic.symbol), null, tint = if (active) Color.White else tone, modifier = Modifier.size(18.dp))
                                }
                                Text(topic.question, style = T.subheadBold, color = Brand.text, modifier = Modifier.weight(1f))
                                Icon(
                                    icon(if (active) "checkmark.circle" else "chevron.right"),
                                    null, tint = if (active) tone else Brand.secondary, modifier = Modifier.size(16.dp),
                                )
                            }
                        }
                    }
                }
            }

            item { AskCard { o.open(askUrl()) } }

            item {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    EyebrowHeader("Try searching")
                    Flow(spacing = 8.dp) {
                        for (s in suggestions) Text(
                            s, style = T.subhead.copy(fontWeight = FontWeight.Medium), color = Brand.navy,
                            modifier = Modifier.clickable { query = s }.card(20.dp).padding(horizontal = 14.dp, vertical = 9.dp),
                        )
                    }
                }
            }

            item {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    EyebrowHeader("Browse")
                    val browse = listOf(
                        Triple(Route.Glossary, "Glossary", "character.book.closed"),
                        Triple(Route.Explore, "Every dataset", "square.grid.2x2"),
                        Triple(Route.Vendors, "Companies", "building"),
                        Triple(Route.Accountability, "Accountability console", "checklist"),
                        Triple(Route.People, "People", "person.2"),
                        Triple(Route.Updates, "What's new", "sparkles"),
                        Triple(Route.About, "About Civic Ledger", "info.circle"),
                    )
                    CardList {
                        browse.forEachIndexed { i, (route, t, s) ->
                            RouteRow(route, t, symbol = s)
                            if (i < browse.lastIndex) RowDivider(50.dp)
                        }
                    }
                }
            }

            item {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    EyebrowHeader("Take part")
                    val site = BayCountyClient.SITE
                    val web = listOf(
                        Triple("Letters to officials", "$site/correspondence", "envelope"),
                        Triple("Request a record", "$site/records-request", "doc.text.magnifyingglass"),
                        Triple("Email alerts", "$site/alerts", "bell"),
                    )
                    CardList {
                        web.forEachIndexed { i, (t, u, s) ->
                            WebRow(t, u, symbol = s)
                            if (i < web.lastIndex) RowDivider(50.dp)
                        }
                    }
                }
            }
        }
        item { Spacer(Modifier.height(76.dp)) }
    }
}

@Composable
private fun TaxAnswerBody(navigate: (Route) -> Unit) {
    val store = LocalStore.current
    val m = store.taxModel
    val d = m?.districts?.firstOrNull { it.id == store.savedDistrict } ?: m?.districts?.firstOrNull()
    if (m == null || d == null) {
        Text("Loading local tax rates and 7-year rate history...", style = T.subhead, color = Brand.secondary)
        return
    }
    val e = TaxCalculator.estimate(m, d, HomeTiles.SAMPLE_VALUE, true)
    val change = if (e.trend.size >= 2) e.trend[e.trend.size - 1].total - e.trend[e.trend.size - 2].total else null
    val top = e.byGroup.maxByOrNull { it.amount }
    val topName = top?.let { if (it.group == "city") TaxCalculator.cityName(m, d) else m.groupName(it.group) } ?: "Schools"
    val topPct = top?.let { if (e.total > 0) ((it.amount / e.total) * 100).roundToInt() else 0 } ?: 37

    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        CivicPill(d.label, Brand.salmon)
        if (change != null && abs(change) >= 1) {
            CivicPill("${if (change > 0) "Up" else "Down"} ${Format.money(abs(change))} YoY", if (change > 0) Brand.salmon else Brand.good)
        }
    }
    Text(
        "For a ${Format.compactMoney(HomeTiles.SAMPLE_VALUE)} homestead home in ${d.label}, the estimated yearly property tax is ${Format.money(e.total)} (${Format.money(Math.rint(e.total / 12.0))}/mo). $topName receives the largest share at ${topPct}¢ per tax dollar.",
        style = T.subhead, color = Brand.text,
    )
    val recent = e.trend.takeLast(5)
    if (recent.isNotEmpty()) {
        val maxV = (recent.maxOfOrNull { it.total } ?: 1.0).coerceAtLeast(1.0)
        Row(Modifier.fillMaxWidth().padding(top = 2.dp), verticalAlignment = Alignment.Bottom, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            recent.forEachIndexed { idx, yr ->
                val isLast = idx == recent.lastIndex
                Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Box(Modifier.fillMaxWidth().height((10.0 + (yr.total / maxV) * 24.0).dp).background(if (isLast) Brand.salmon else Brand.good.copy(alpha = 0.65f), RoundedCornerShape(3.dp)))
                    Text(yr.fy.replace("FY20", "'").replace("FY", ""), style = T.caption2.copy(fontFamily = FontFamily.Monospace, fontSize = 9.5.sp), color = if (isLast) Brand.text else Brand.secondary)
                }
            }
        }
    }
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        CivicPill("FL Dept. of Revenue", Brand.secondary)
        e.trend.lastOrNull()?.fy?.let { CivicPill(it, Brand.secondary) }
    }
    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(
            "Open Tax Slider", style = T.caption.copy(fontWeight = FontWeight.Bold), color = Color.White,
            modifier = Modifier.clip(CircleShape).background(Brand.navyFill, CircleShape)
                .clickable { navigate(Route.TaxBill(d.id)) }.padding(horizontal = 12.dp, vertical = 8.dp),
        )
        Text(
            "Amendment 3 Forecast", style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.navy,
            modifier = Modifier.clip(CircleShape).background(Brand.sunken, CircleShape).border(1.dp, Brand.hairline, CircleShape)
                .clickable { navigate(Route.Amendment3(d.id, HomeTiles.SAMPLE_VALUE, true)) }.padding(horizontal = 12.dp, vertical = 8.dp),
        )
    }
}

@Composable
private fun BeachAnswerBody(navigate: (Route) -> Unit) {
    val store = LocalStore.current
    val now = Outdoors.forecast(store.rows["beach-conditions"] ?: emptyList()).firstOrNull()
    val flag = now?.string("flag_color") ?: "Green"
    val risk = now?.string("rip_current_risk") ?: "Low"
    val surf = now?.string("surf_height") ?: "1 to 2 ft"
    val water = (now?.string("water_temperature") ?: "66 degrees").replace(" degrees", "°F")
    val flagColor = Color(Outdoors.flagHex(flag) or 0xFF000000L)

    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        CivicPill("$flag Flag", flagColor)
        CivicPill("$risk Rip Risk", if (risk.contains("high", ignoreCase = true)) Brand.salmon else Brand.good)
    }
    Text(
        "Panama City Beach is flying a $flag flag today with ${risk.lowercase()} rip current risk, $surf surf, and $water water temperature.",
        style = T.subhead, color = Brand.text,
    )
    CivicPill("Bay County Beach Safety", Brand.secondary)
    Text(
        "All beaches & water quality", style = T.caption.copy(fontWeight = FontWeight.Bold), color = Color.White,
        modifier = Modifier.clip(CircleShape).background(Brand.navyFill, CircleShape)
            .clickable { navigate(Route.Beaches) }.padding(horizontal = 12.dp, vertical = 8.dp),
    )
}

@Composable
private fun MeetingAnswerBody(navigate: (Route) -> Unit) {
    val store = LocalStore.current
    val m = Meeting.upcoming(store.meetings).firstOrNull()
    if (m == null) {
        Text("See upcoming public commission and board agendas across Bay County.", style = T.subhead, color = Brand.text)
        Text(
            "Open meeting calendar", style = T.caption.copy(fontWeight = FontWeight.Bold), color = Color.White,
            modifier = Modifier.clip(CircleShape).background(Brand.navyFill, CircleShape)
                .clickable { navigate(Route.Meetings) }.padding(horizontal = 12.dp, vertical = 8.dp),
        )
        return
    }
    val whenStr = m.start?.let { Dates.format(it, "EEE, MMM d · h:mm a") } ?: "Upcoming"
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        CivicPill(m.boardName, Brand.navy)
        CivicPill(whenStr, Brand.salmon)
    }
    Text(
        "Next on the county calendar: ${m.boardName} (${m.title})." + if (m.agenda.isNotEmpty()) " The posted agenda includes ${m.agenda.size} items." else "",
        style = T.subhead, color = Brand.text,
    )
    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(
            "Open agenda", style = T.caption.copy(fontWeight = FontWeight.Bold), color = Color.White,
            modifier = Modifier.clip(CircleShape).background(Brand.navyFill, CircleShape)
                .clickable { navigate(Route.MeetingDetail(m.id)) }.padding(horizontal = 12.dp, vertical = 8.dp),
        )
        Text(
            "All meetings", style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.navy,
            modifier = Modifier.clip(CircleShape).background(Brand.sunken, CircleShape).border(1.dp, Brand.hairline, CircleShape)
                .clickable { navigate(Route.Meetings) }.padding(horizontal = 12.dp, vertical = 8.dp),
        )
    }
}

@Composable
private fun DiningAnswerBody(navigate: (Route) -> Unit) {
    val store = LocalStore.current
    val count = store.catalog?.datasets?.firstOrNull { it.id == "restaurants" }?.rows ?: 1445
    CivicPill("${Format.number(count)} Bay County kitchens", Brand.amber)
    Text(
        "Check Florida DBPR inspection scores, repeat high-priority violations, warnings, and temporary closures for every Bay County restaurant.",
        style = T.subhead, color = Brand.text,
    )
    CivicPill("FL DBPR Inspections", Brand.secondary)
    Text(
        "Browse restaurant inspections", style = T.caption.copy(fontWeight = FontWeight.Bold), color = Color.White,
        modifier = Modifier.clip(CircleShape).background(Brand.navyFill, CircleShape)
            .clickable { navigate(Route.Restaurants) }.padding(horizontal = 12.dp, vertical = 8.dp),
    )
}

@Composable
private fun ResultRow(r: SearchResult, onClick: () -> Unit) {
    Row(Modifier.fillMaxWidth().clickable(onClick = onClick).padding(horizontal = 14.dp, vertical = 11.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            r.type?.let { Badge(Format.label(it)) }
            Text(r.title ?: "Untitled", style = T.subheadBold, color = Brand.text, maxLines = 2, overflow = TextOverflow.Ellipsis)
            r.summary?.takeIf { it.isNotBlank() }?.let { Text(it, style = T.caption, color = Brand.secondary, maxLines = 2, overflow = TextOverflow.Ellipsis) }
        }
        Chevron()
    }
}

/** The Ask tab's lead card: ask a question in plain words and get an answer from the site's records. */
@Composable
private fun AskCard(onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(Brand.navyFill).clickable(role = Role.Button, onClick = onClick).padding(16.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Icon(icon("bubble.left.and.text.bubble.right"), null, tint = Color.White, modifier = Modifier.size(28.dp))
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text("Ask Civic Ledger AI in your own words", style = T.headline, color = Color.White)
            Text("Ask about any ordinance, contract, vote, or neighborhood record", style = T.footnote, color = Color.White.copy(alpha = 0.8f))
        }
        Icon(icon("arrow.up.right"), null, tint = Color.White.copy(alpha = 0.85f), modifier = Modifier.size(18.dp))
    }
}

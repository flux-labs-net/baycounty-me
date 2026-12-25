package me.baycounty.app.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import me.baycounty.app.Route
import me.baycounty.app.ui.*
import me.baycounty.kit.Format

private enum class LifeMoment(val label: String) {
    ALL("All topics"), MOVED("Just moved"), STORM("Storm prep"), VOTING("Voting")
}

private data class TopicAction(val label: String, val route: Route)

private data class EverydayTopic(
    val title: String,
    val subtitle: String,
    val iconKind: CivicIconKind,
    val badge: String,
    val tone: Color,
    val actions: List<TopicAction>,
    val moments: Set<LifeMoment>,
)

/**
 * Civic Ledger Calm Explore hub: 5 plain-English everyday topics with custom editorial icons,
 * plus a dedicated Layer 3 Public Records Library card for journalists and researchers.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun CivicExploreScreen() {
    val store = LocalStore.current
    val nav = LocalNav.current
    var moment by rememberSaveable { mutableStateOf(LifeMoment.ALL) }

    val restaurantCount = store.catalog?.datasets?.firstOrNull { it.id == "restaurants" }?.rows ?: 1445
    val datasetCount = store.catalog?.datasets?.size ?: 160

    val topics = listOf(
        EverydayTopic(
            "Home, Utilities & Trash",
            "Pickup days, water/sewer rates & alerts",
            CivicIconKind.HOME, "Everyday", Brand.good,
            listOf(
                TopicAction("Trash and utilities", Route.Utilities(store.home)),
                TopicAction("Storms and alerts", Route.Emergency),
                TopicAction("Hurricane prep", Route.HurricanePrep),
            ),
            setOf(LifeMoment.ALL, LifeMoment.MOVED, LifeMoment.STORM),
        ),
        EverydayTopic(
            "Property Taxes & Bills",
            "Your bill slider, exemptions & Amendment 3",
            CivicIconKind.TAX, "FY2027", Brand.salmon,
            listOf(
                TopicAction("Tax bill", Route.TaxBill()),
                TopicAction("Tax calculator", Route.TaxCalculator()),
                TopicAction("All money →", Route.MoneyHub),
            ),
            setOf(LifeMoment.ALL, LifeMoment.MOVED),
        ),
        EverydayTopic(
            "Beaches, Parks & Dining",
            "Daily flags, parks & restaurant inspections",
            CivicIconKind.BEACH, "${Format.number(restaurantCount.toDouble())} spots", Brand.blue,
            listOf(
                TopicAction("Beaches", Route.Beaches),
                TopicAction("Restaurants", Route.Restaurants),
                TopicAction("Parks and trails", Route.Parks),
                TopicAction("Things to do", Route.Events),
            ),
            setOf(LifeMoment.ALL, LifeMoment.MOVED),
        ),
        EverydayTopic(
            "Schools & Local Meetings",
            "School zones, grades & agendas this week",
            CivicIconKind.SCHOOLS, "Calendars", Brand.amber,
            listOf(
                TopicAction("Schools", Route.Schools),
                TopicAction("Meetings", Route.Meetings),
            ),
            setOf(LifeMoment.ALL, LifeMoment.MOVED, LifeMoment.VOTING),
        ),
        EverydayTopic(
            "Your Town & Officials",
            "All 9 local governments & who holds seats",
            CivicIconKind.TOWN, "9 govs", Brand.navy,
            listOf(
                TopicAction("Every government →", Route.GovernmentsHub),
                TopicAction("Officials", Route.People),
                TopicAction("2026 candidates", Route.Dataset("candidates-2026")),
            ),
            setOf(LifeMoment.ALL, LifeMoment.VOTING),
        ),
    )

    LazyColumn(
        Modifier.fillMaxSize().background(Brand.canvas).statusBarsPadding(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 108.dp),
        verticalArrangement = Arrangement.spacedBy(15.dp),
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        "Explore Bay County",
                        style = T.title2.copy(fontSize = 27.sp, lineHeight = 32.sp),
                        color = Brand.text,
                        modifier = Modifier.weight(1f).semantics { heading() },
                    )
                    CivicPill("5 Everyday Topics", Brand.good)
                }
                Text("Plain-English guides first. Raw datasets stay in the library below.", style = T.subhead, color = Brand.secondary)
            }
        }
        item {
            val shape = RoundedCornerShape(12.dp)
            Row(
                Modifier.fillMaxWidth().heightIn(min = 46.dp).clip(shape).background(Brand.surface, shape)
                    .border(1.5.dp, Brand.navy.copy(alpha = 0.8f), shape)
                    .clickable { nav.push(Route.Search) }.padding(horizontal = 14.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                CivicIcon(CivicIconKind.SEARCH, size = 17.dp)
                Text("Search taxes, restaurants, votes, roads…", style = T.subhead, color = Brand.secondary)
            }
        }
        item {
            LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                items(LifeMoment.entries) { m ->
                    val on = moment == m
                    val shape = CircleShape
                    Text(
                        m.label,
                        style = T.subheadBold.copy(fontSize = 14.sp),
                        color = if (on) Color.White else Brand.text,
                        modifier = Modifier.clip(shape)
                            .background(if (on) Brand.navyFill else Brand.surface, shape)
                            .border(1.dp, if (on) Brand.navyFill else Brand.hairline, shape)
                            .clickable { moment = m }
                            .padding(horizontal = 14.dp, vertical = 8.dp),
                    )
                }
            }
        }
        items(topics.filter { moment == LifeMoment.ALL || it.moments.contains(moment) }, key = { it.title }) { topic ->
            Column(
                Modifier.fillMaxWidth().card(16.dp).padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(11.dp),
            ) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.Top, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    CivicIconBadge(topic.iconKind, boxSize = 38.dp, iconSize = 20.dp)
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(topic.title, style = T.serifTitle, color = Brand.text)
                        Text(topic.subtitle, style = T.caption, color = Brand.secondary)
                    }
                    CivicPill(topic.badge, topic.tone)
                }
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    for (a in topic.actions) {
                        val chipShape = CircleShape
                        Text(
                            a.label,
                            style = T.caption.copy(fontWeight = FontWeight.SemiBold),
                            color = Brand.text,
                            modifier = Modifier.clip(chipShape)
                                .background(Brand.canvas, chipShape)
                                .border(1.dp, Brand.hairline, chipShape)
                                .clickable { nav.push(a.route) }
                                .padding(horizontal = 12.dp, vertical = 8.dp),
                        )
                    }
                }
            }
        }
        item {
            val vaultShape = RoundedCornerShape(16.dp)
            Column(
                Modifier
                    .fillMaxWidth()
                    .clip(vaultShape)
                    .background(Brand.navyFill, vaultShape)
                    .clickable { nav.push(Route.RecordsLibrary) }
                    .testTag("recordsLibraryCard")
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        "LAYER 3 · FOR POWER USERS",
                        style = T.monoEyebrow.copy(fontSize = 10.sp),
                        color = Color(0xFF38C6B4),
                        modifier = Modifier.weight(1f),
                    )
                    Text(
                        "$datasetCount Datasets",
                        style = T.caption2.copy(fontFamily = FontFamily.Monospace, fontWeight = FontWeight.SemiBold),
                        color = Color.White,
                        modifier = Modifier.background(Color.White.opacityOrAlpha(0.14f), CircleShape).padding(horizontal = 9.dp, vertical = 4.dp),
                    )
                }
                Row(verticalAlignment = Alignment.Top, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    CivicIcon(CivicIconKind.LIBRARY, size = 24.dp, monoWhite = true)
                    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                        Text("Public Records Library", style = T.serifTitle.copy(fontSize = 18.sp), color = Color.White)
                        Text(
                            "Audits, CRA spending, Money Map, donor links, Accountability & raw CSVs →",
                            style = T.caption,
                            color = Color.White.copy(alpha = 0.8f),
                        )
                    }
                }
            }
        }
    }
}

private fun Color.opacityOrAlpha(a: Float): Color = copy(alpha = a)

private data class LibraryToolTile(
    val title: String,
    val detail: String,
    val iconKind: CivicIconKind,
    val route: Route,
)

/** Layer 3 Public Records Library: all investigative tools, accountability & 160 raw datasets separated from daily views. */
@Composable
fun PublicRecordsLibraryScreen() {
    val store = LocalStore.current
    val nav = LocalNav.current
    val count = store.catalog?.datasets?.size ?: 160
    val tools = listOf(
        LibraryToolTile("Money Map", "Contracts & grants", CivicIconKind.TAX, Route.MoneyMap),
        LibraryToolTile("Donor Links", "Campaign overlaps", CivicIconKind.TOWN, Route.DonorContracts),
        LibraryToolTile("CRA Increment", "Tax diversions", CivicIconKind.ALERTS, Route.CRAIncrement),
        LibraryToolTile("Audit Findings", "Repeat citations", CivicIconKind.LIBRARY, Route.Dataset("audit-findings")),
        LibraryToolTile("Budget Diff", "Multi-year diffs", CivicIconKind.MEETINGS, Route.BudgetCompare()),
        LibraryToolTile("Accountability", "Promises & status", CivicIconKind.SCHOOLS, Route.Accountability),
    )

    Screen("Public Records Library", spacing = 18) {
        item {
            val shape = RoundedCornerShape(16.dp)
            Column(
                Modifier.fillMaxWidth().clip(shape).background(Brand.navyFill, shape).padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Text("ZERO DATA REMOVED · CLEANLY SEPARATED", style = T.monoEyebrow.copy(fontSize = 10.sp), color = Color(0xFF38C6B4))
                Text("Every dataset, audit & investigative tool", style = T.serifTitle.copy(fontSize = 20.sp), color = Color.White)
                Text("Journalists, commissioners and researchers get full depth here without cluttering the daily home screen.", style = T.caption, color = Color.White.copy(alpha = 0.82f))
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                EyebrowHeader("Investigative tools")
                Grid2(tools) { t, m ->
                    Row(
                        m.card(13.dp).clickable { nav.push(t.route) }.padding(12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        CivicIcon(t.iconKind, size = 19.dp)
                        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text(t.title, style = T.subheadBold, color = Brand.text, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            Text(t.detail, style = T.caption2, color = Brand.secondary, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                EyebrowHeader("All archives & civic action")
                CardList {
                    RouteRow(Route.Explore, "All $count raw datasets", "Filter, search & download CSV/JSON", "square.grid.2x2")
                    RowDivider(50.dp)
                    RouteRow(Route.Vendors, "Companies & vendors", "Top paid contractors countywide", "building")
                    RowDivider(50.dp)
                    RouteRow(Route.Dataset("votes"), "How they voted", "Every recorded roll call", "checkmark.rectangle")
                    RowDivider(50.dp)
                    RouteRow(Route.Glossary, "Plain-English civic glossary", "Millage, CRA, homestead & finance terms", "character.book.closed")
                    RowDivider(50.dp)
                    RouteRow(Route.About, "About Civic Ledger", "Public sources, privacy & Flux Labs", "info.circle")
                }
            }
        }
    }
}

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
import androidx.compose.foundation.layout.Spacer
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
import androidx.compose.material3.Icon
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
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import me.baycounty.app.Route
import me.baycounty.app.ui.*
import me.baycounty.kit.Format

private enum class LifeMoment(val label: String) {
    ALL("All chapters"), MOVED("Just moved"), STORM("Storm prep"), VOTING("Voting")
}

private data class ChapterAction(val label: String, val route: Route)

private data class Chapter(
    val title: String,
    val subtitle: String,
    val code: String,
    val badge: String,
    val tone: Color,
    val actions: List<ChapterAction>,
    val moments: Set<LifeMoment>,
)

/** Civic Ledger 4-Chapter Explore hub replacing long menu lists while preserving every record route. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun CivicExploreScreen() {
    val store = LocalStore.current
    val nav = LocalNav.current
    var moment by rememberSaveable { mutableStateOf(LifeMoment.ALL) }

    val voteCount = store.catalog?.datasets?.firstOrNull { it.id == "votes" }?.rows
    val restaurantCount = store.catalog?.datasets?.firstOrNull { it.id == "restaurants" }?.rows ?: 875
    val roadCount = store.catalog?.datasets?.firstOrNull { it.id == "road-contracts" }?.rows ?: 17
    val datasetCount = store.catalog?.datasets?.size ?: 100

    val chapters = listOf(
        Chapter(
            "Your Money & Taxes",
            "Tax bills, city budgets, contracts & CRAs",
            "$", "45 records", Brand.salmon,
            listOf(
                ChapterAction("Tax bill", Route.TaxBill()),
                ChapterAction("Tax calculator", Route.TaxCalculator()),
                ChapterAction("Budgets", Route.BudgetCompare()),
                ChapterAction("Contracts", Route.Dataset("contracts")),
                ChapterAction("All money →", Route.MoneyHub),
            ),
            setOf(LifeMoment.ALL, LifeMoment.MOVED),
        ),
        Chapter(
            "Outdoors, Dining & Schools",
            "Beach flags, restaurants, parks & school zones",
            "OD", "$restaurantCount spots", Brand.good,
            listOf(
                ChapterAction("Restaurants", Route.Restaurants),
                ChapterAction("Beaches", Route.Beaches),
                ChapterAction("Parks and trails", Route.Parks),
                ChapterAction("Schools", Route.Schools),
                ChapterAction("Things to do", Route.Events),
            ),
            setOf(LifeMoment.ALL, LifeMoment.MOVED),
        ),
        Chapter(
            "Storms, Roads & Safety",
            "Evacuation zones, $roadCount FDOT jobs, utilities & police",
            "EM", "Live status", Brand.amber,
            listOf(
                ChapterAction("Storms and alerts", Route.Emergency),
                ChapterAction("Hurricane prep", Route.HurricanePrep),
                ChapterAction("Trash and utilities", Route.Utilities(store.home)),
                ChapterAction("Police, fire & Sheriff", Route.PublicSafety),
                ChapterAction("Road projects", Route.Dataset("road-contracts")),
            ),
            setOf(LifeMoment.ALL, LifeMoment.STORM, LifeMoment.MOVED),
        ),
        Chapter(
            "Who Decides & Elections",
            "Officials, recorded votes, donors & 2026 ballots",
            "GV", voteCount?.let { "${Format.number(it.toDouble())} votes" } ?: "11,812 votes", Brand.blue,
            listOf(
                ChapterAction("Officials", Route.People),
                ChapterAction("Meetings", Route.Meetings),
                ChapterAction("How they voted", Route.Dataset("votes")),
                ChapterAction("2026 candidates", Route.Dataset("candidates-2026")),
                ChapterAction("Every government →", Route.GovernmentsHub),
            ),
            setOf(LifeMoment.ALL, LifeMoment.VOTING),
        ),
    )

    LazyColumn(
        Modifier.fillMaxSize().background(Brand.canvas).statusBarsPadding(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 108.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        item {
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("Explore Bay County", style = T.title2.copy(fontSize = 27.sp, lineHeight = 32.sp), color = Brand.text,
                        modifier = Modifier.weight(1f).semantics { heading() })
                    CivicPill("$datasetCount+ datasets", Brand.navy)
                }
                Text("Everything Civic Ledger tracks, grouped into 4 plain chapters.", style = T.subhead, color = Brand.secondary)
            }
        }
        item {
            val shape = RoundedCornerShape(12.dp)
            Row(
                Modifier.fillMaxWidth().heightIn(min = 46.dp).clip(shape).background(Brand.surface, shape)
                    .border(1.5.dp, Brand.navy.copy(alpha = 0.85f), shape)
                    .clickable { nav.push(Route.Search) }.padding(horizontal = 14.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Icon(icon("magnifyingglass"), null, tint = Brand.text, modifier = Modifier.size(18.dp))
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
        items(chapters.filter { moment == LifeMoment.ALL || it.moments.contains(moment) }, key = { it.title }) { ch ->
            Column(
                Modifier.fillMaxWidth().card(16.dp).padding(15.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.Top, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Box(
                        Modifier.size(38.dp).background(ch.tone.copy(alpha = 0.14f), RoundedCornerShape(10.dp)),
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(ch.code, style = T.monoData.copy(fontSize = 13.sp), color = ch.tone)
                    }
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                        Text(ch.title, style = T.serifTitle, color = Brand.text)
                        Text(ch.subtitle, style = T.caption, color = Brand.secondary)
                    }
                    CivicPill(ch.badge, ch.tone)
                }
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    for (a in ch.actions) {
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
            CardList {
                RouteRow(Route.Explore, "Browse all $datasetCount+ raw datasets", "CSV downloads & developer reference", "square.grid.2x2")
                RowDivider(50.dp)
                RouteRow(Route.Glossary, "Plain-English civic glossary", "Millage, CRA, homestead & public finance terms", "character.book.closed")
                RowDivider(50.dp)
                RouteRow(Route.About, "About Civic Ledger", "Public sources, privacy & Flux Labs", "info.circle")
            }
        }
    }
}

package me.baycounty.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Icon
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import me.baycounty.app.Tab
import me.baycounty.kit.Format
import me.baycounty.kit.Government
import me.baycounty.kit.HomeTiles
import me.baycounty.kit.TaxCalculator

/** Archival CL Monogram ("CL" over terracotta rule and emerald notch). */
@Composable
fun CivicLedgerMark(size: Dp = 28.dp, modifier: Modifier = Modifier) {
    val ink = Color(0xFF112236)
    val cream = Color(0xFFFCFBF7)
    val emerald = Color(0xFF38C6B4)
    val shape = RoundedCornerShape(size * 0.25f)
    Box(
        modifier.size(size).clip(shape).background(ink, shape).border(1.dp, Color.White.copy(alpha = 0.18f), shape),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy((size.value * 0.05f).dp)) {
            Text("CL", fontFamily = FontFamily.Serif, fontWeight = FontWeight.Bold, fontSize = (size.value * 0.42f).sp, lineHeight = (size.value * 0.44f).sp, color = cream)
            Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                Box(Modifier.width(size * 0.40f).height((size.value * 0.09f).coerceAtLeast(2f).dp).background(Brand.salmon, CircleShape))
                Box(Modifier.width(size * 0.14f).height((size.value * 0.09f).coerceAtLeast(2f).dp).background(emerald, CircleShape))
            }
        }
    }
}

/** Monospace status/count pill matching Civic Atlas web styling. */
@Composable
fun CivicPill(text: String, tone: Color = Brand.navy, filled: Boolean = false) {
    Text(
        text,
        style = T.caption2.copy(fontFamily = FontFamily.Monospace, fontWeight = FontWeight.SemiBold),
        color = if (filled) Color.White else tone,
        maxLines = 1,
        overflow = TextOverflow.Ellipsis,
        modifier = Modifier
            .background(if (filled) tone else tone.copy(alpha = 0.12f), CircleShape)
            .padding(horizontal = 9.dp, vertical = 4.dp),
    )
}

/** Editorial masthead replacing standard Material TopAppBar on My Street Home. */
@Composable
fun CivicMasthead(
    placeLabel: String,
    hasAlerts: Boolean,
    signedIn: Boolean,
    simpleMode: Boolean? = null,
    onToggleMode: (() -> Unit)? = null,
    onBrandTap: () -> Unit,
    onPlaceTap: () -> Unit,
    onAlertsTap: () -> Unit,
    onAccountTap: () -> Unit,
) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(
                Modifier.clip(RoundedCornerShape(8.dp)).clickable(onClick = onBrandTap).padding(vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                CivicLedgerMark(size = 26.dp)
                Text("Civic Ledger", style = T.serifTitle, color = Brand.text, maxLines = 1)
            }
            Spacer(Modifier.weight(1f))
            Row(
                Modifier
                    .heightIn(min = 36.dp)
                    .clip(CircleShape)
                    .background(Brand.surface, CircleShape)
                    .border(1.5.dp, Brand.navy.copy(alpha = 0.7f), CircleShape)
                    .clickable(role = Role.Button, onClick = onPlaceTap)
                    .testTag("placeSwitcherButton")
                    .padding(horizontal = 11.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Box(Modifier.size(7.dp).background(Brand.salmon, CircleShape))
                Text(placeLabel, style = T.caption.copy(fontWeight = FontWeight.SemiBold), color = Brand.text, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Icon(icon("chevron.down"), null, tint = Brand.secondary, modifier = Modifier.size(14.dp))
            }
            Box(
                Modifier.size(36.dp).clip(CircleShape).background(Brand.surface, CircleShape).border(1.dp, Brand.hairline, CircleShape)
                    .clickable(onClick = onAlertsTap).semantics { contentDescription = "Emergencies and alerts" },
                contentAlignment = Alignment.Center,
            ) {
                CivicIcon(CivicIconKind.ALERTS, size = 17.dp)
                if (hasAlerts) Box(Modifier.align(Alignment.TopEnd).padding(6.dp).size(8.dp).background(Brand.salmon, CircleShape))
            }
            Box(
                Modifier.size(36.dp).clip(CircleShape)
                    .background(if (signedIn) Brand.navyFill else Brand.surface, CircleShape)
                    .border(1.dp, if (signedIn) Brand.navyFill else Brand.hairline, CircleShape)
                    .clickable(onClick = onAccountTap).semantics { contentDescription = if (signedIn) "My home" else "Sign in" },
                contentAlignment = Alignment.Center,
            ) {
                Icon(icon("person"), null, tint = if (signedIn) Color.White else Brand.text, modifier = Modifier.size(18.dp))
            }
        }
        Box(Modifier.fillMaxWidth().height(1.5.dp).background(Brand.navy.copy(alpha = 0.85f)))
        if (simpleMode != null && onToggleMode != null) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(
                    if (simpleMode) "CALM VIEW · 4 EVERYDAY ANSWERS" else "FULL VIEW · ALL CARDS & EVENTS",
                    style = T.caption2.copy(fontFamily = FontFamily.Monospace, fontWeight = FontWeight.SemiBold, letterSpacing = 0.6.sp),
                    color = Brand.secondary,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f),
                )
                Row(
                    Modifier
                        .clip(CircleShape)
                        .background(Brand.sunken, CircleShape)
                        .border(1.dp, Brand.hairline, CircleShape)
                        .clickable(role = Role.Button, onClick = onToggleMode)
                        .testTag("viewModeToggle")
                        .padding(2.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(2.dp),
                ) {
                    Text(
                        "Simple",
                        style = T.caption2.copy(fontWeight = FontWeight.Bold, fontSize = 10.5.sp),
                        color = if (simpleMode) Color.White else Brand.secondary,
                        modifier = Modifier
                            .background(if (simpleMode) Brand.good else Color.Transparent, CircleShape)
                            .padding(horizontal = 8.dp, vertical = 4.dp),
                    )
                    Text(
                        "Full",
                        style = T.caption2.copy(fontWeight = FontWeight.Bold, fontSize = 10.5.sp),
                        color = if (!simpleMode) Color.White else Brand.secondary,
                        modifier = Modifier
                            .background(if (!simpleMode) Brand.navyFill else Color.Transparent, CircleShape)
                            .padding(horizontal = 8.dp, vertical = 4.dp),
                    )
                }
            }
        }
    }
}

/** Floating Deep Gulf Ink capsule bottom dock (`My Street` · terracotta `Ask` · `Explore`). */
@Composable
fun CivicFloatingDock(selected: Tab, onSelect: (Tab) -> Unit, modifier: Modifier = Modifier) {
    val dockBg = if (Brand.dark) Color(0xFF182536) else Color(0xFF112236)
    val dockBorder = if (Brand.dark) Color(0xFF2A3B52) else Color.White.copy(alpha = 0.12f)
    Row(
        modifier
            .navigationBarsPadding()
            .padding(horizontal = 16.dp, vertical = 10.dp)
            .fillMaxWidth()
            .shadow(18.dp, CircleShape)
            .clip(CircleShape)
            .background(dockBg, CircleShape)
            .border(1.dp, dockBorder, CircleShape)
            .padding(6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        DockTabItem(Tab.HOME, "My Street", CivicIconKind.HOME, selected == Tab.HOME, Modifier.weight(1f).testTag("dock-home")) { onSelect(Tab.HOME) }
        val askSelected = selected == Tab.SEARCH
        Row(
            Modifier
                .heightIn(min = 44.dp)
                .clip(CircleShape)
                .background(Brand.salmon, CircleShape)
                .then(if (askSelected) Modifier.border(1.5.dp, Color.White.copy(alpha = 0.75f), CircleShape) else Modifier)
                .clickable(role = Role.Tab) { onSelect(Tab.SEARCH) }
                .testTag("dock-ask")
                .semantics { this.selected = askSelected }
                .padding(horizontal = 18.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            CivicIcon(CivicIconKind.ASK, size = 16.dp, monoWhite = true)
            Text("Ask", style = T.subheadBold, color = Color.White, maxLines = 1)
        }
        DockTabItem(Tab.LIVING, "Explore", CivicIconKind.EXPLORE, selected == Tab.LIVING, Modifier.weight(1f).testTag("dock-explore")) { onSelect(Tab.LIVING) }
    }
}

@Composable
private fun DockTabItem(tab: Tab, label: String, iconKind: CivicIconKind, active: Boolean, modifier: Modifier, onClick: () -> Unit) {
    Row(
        modifier
            .heightIn(min = 44.dp)
            .clip(CircleShape)
            .background(if (active) Color.White.copy(alpha = 0.15f) else Color.Transparent, CircleShape)
            .clickable(role = Role.Tab, onClick = onClick)
            .semantics { selected = active }
            .padding(horizontal = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
    ) {
        CivicIcon(iconKind, size = 16.dp, monoWhite = true)
        Text(label, style = T.subheadBold.copy(fontSize = 13.5.sp), color = if (active) Color.White else Color.White.copy(alpha = 0.75f), maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

/** Multi-jurisdiction switcher sheet (`United States / Florida / Bay County / Towns`). */
@Composable
fun PlaceSwitcherSheet(
    activeTown: String?,
    onDismiss: () -> Unit,
    onEditHome: () -> Unit,
    onSelectGov: (String) -> Unit,
) {
    val store = LocalStore.current
    val opener = rememberOpener()
    val state = rememberModalBottomSheetState(skipPartiallyExpanded = true)
    val order = listOf("lh", "pc", "pcb", "cw", "sp", "parker", "mb", "county")
    val municipalities = store.governments
        .filter { it.kind == "city" || it.kind == "county" }
        .sortedWith(compareBy({ val i = order.indexOf(it.govID); if (i == -1) 99 else i }, { it.name }))

    fun estimatedTax(gov: Government): Double? {
        val m = store.taxModel ?: return null
        val target = when (gov.govID) {
            "lh" -> "Lynn Haven"
            "pc" -> "Panama City"
            "pcb" -> "Panama City Beach"
            "cw" -> "Callaway"
            "sp" -> "Springfield"
            "parker" -> "Parker"
            "mb" -> "Mexico Beach"
            "county" -> "Unincorporated Bay County"
            else -> gov.name
        }
        val d = m.districts.firstOrNull { it.id == target || it.label.contains(target, ignoreCase = true) } ?: return null
        return TaxCalculator.estimate(m, d, HomeTiles.SAMPLE_VALUE, true).total
    }

    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = state, containerColor = Brand.canvas) {
        Column(
            Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal = 18.dp).padding(bottom = 28.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text("CIVIC LEDGER · PLACE SCOPE", style = T.monoEyebrow, color = Brand.salmon)
                    Text("Switch Place", style = T.title2, color = Brand.text)
                }
                Box(
                    Modifier.size(32.dp).clip(CircleShape).background(Brand.sunken, CircleShape).clickable(onClick = onDismiss),
                    contentAlignment = Alignment.Center,
                ) { Icon(icon("xmark"), "Close", tint = Brand.text, modifier = Modifier.size(16.dp)) }
            }

            Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                ScopeCrumb("United States", active = false) { onDismiss(); opener.openSite("/us") }
                Text("/", style = T.caption.copy(fontFamily = FontFamily.Monospace), color = Brand.secondary)
                ScopeCrumb("Florida", active = false) { onDismiss(); opener.openSite("/fl") }
                Text("/", style = T.caption.copy(fontFamily = FontFamily.Monospace), color = Brand.secondary)
                ScopeCrumb("Bay County", active = true) {}
            }

            Row(
                Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(Brand.surface, RoundedCornerShape(14.dp))
                    .border(1.5.dp, Brand.navy.copy(alpha = 0.7f), RoundedCornerShape(14.dp)).padding(14.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text("YOUR SAVED STREET", style = T.monoEyebrow, color = Brand.good)
                    val h = store.home
                    Text(h?.display ?: "No address saved yet", style = T.subheadBold, color = Brand.text)
                    Text(h?.subtitle?.ifEmpty { "Tap Edit to set your home" } ?: "Add your street for trash day, zones & tax slice", style = T.caption, color = Brand.secondary)
                }
                Text(
                    if (store.home == null) "Set" else "Edit",
                    style = T.caption.copy(fontWeight = FontWeight.Bold),
                    color = Color.White,
                    modifier = Modifier.clip(CircleShape).background(Brand.navyFill, CircleShape)
                        .clickable { onDismiss(); onEditHome() }.padding(horizontal = 12.dp, vertical = 7.dp),
                )
            }

            Text("TOWNS & COUNTY IN BAY COUNTY", style = T.monoEyebrow, color = Brand.secondary)
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                for (g in municipalities) {
                    val isHere = activeTown?.let { g.name.contains(it, ignoreCase = true) || it.contains(g.name, ignoreCase = true) } ?: (g.govID == "county")
                    val shape = RoundedCornerShape(13.dp)
                    Row(
                        Modifier.fillMaxWidth().clip(shape)
                            .background(if (isHere) Brand.salmon.copy(alpha = 0.08f) else Brand.surface, shape)
                            .border(if (isHere) 1.5.dp else 1.dp, if (isHere) Brand.salmon else Brand.hairline, shape)
                            .clickable { onDismiss(); onSelectGov(g.govID) }
                            .padding(horizontal = 14.dp, vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text(g.name, style = T.subheadBold, color = Brand.text)
                            val sub = listOfNotNull(
                                g.population?.let { "${Format.number(Math.rint(it))} residents" },
                                g.budgetTotal?.let { "${Format.compactMoney(it)} budget" },
                            ).joinToString(" · ")
                            if (sub.isNotEmpty()) Text(sub, style = T.caption, color = Brand.secondary)
                        }
                        val est = estimatedTax(g)
                        if (est != null) {
                            CivicPill(if (isHere) "${Format.money(est)} · Here" else Format.money(est), if (isHere) Brand.salmon else Brand.secondary)
                        } else if (isHere) {
                            CivicPill("Here", Brand.salmon)
                        }
                        Chevron()
                    }
                }
            }

            Row(
                Modifier.fillMaxWidth().clip(RoundedCornerShape(13.dp)).background(Brand.sunken, RoundedCornerShape(13.dp))
                    .border(1.dp, Brand.hairline, RoundedCornerShape(13.dp))
                    .clickable { onDismiss(); opener.openSite("/fl") }
                    .padding(14.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text("Browse Florida (/fl) or United States (/us)", style = T.subheadBold, color = Brand.text)
                    Text("See state benchmarks & upcoming Civic Ledger counties", style = T.caption, color = Brand.secondary)
                }
                Icon(icon("arrow.up.right"), null, tint = Brand.salmon, modifier = Modifier.size(18.dp))
            }
        }
    }
}

@Composable
private fun ScopeCrumb(label: String, active: Boolean, onClick: () -> Unit) {
    val shape = RoundedCornerShape(8.dp)
    Text(
        label,
        style = T.caption2.copy(fontFamily = FontFamily.Monospace, fontWeight = if (active) FontWeight.Bold else FontWeight.Medium),
        color = if (active) Color.White else Brand.secondary,
        modifier = Modifier.clip(shape).background(if (active) Brand.navyFill else Brand.sunken, shape)
            .clickable(onClick = onClick).padding(horizontal = 10.dp, vertical = 6.dp),
    )
}

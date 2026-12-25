import XCTest

/// Opens Your money via Explore -> All money and checks each card pushes one level cleanly.
final class MoneyTabTests: XCTestCase {
    let cards: [(card: String, title: String)] = [
        ("Tax calculator", "Tax Dollars"),
        ("Budgets", "Budgets by fund and department"),
        ("CRA spending", "CRA Spending"),
        ("Contracts", "Contracts"),
        ("Accountability console", "Accountability"),
        ("2026 candidates", "2026 local candidates"),
    ]

    func testEachCardOpensItsOwnScreen() {
        let app = XCUIApplication()
        app.launchArguments += ["-setupSeen", "YES"]
        app.launch()
        let exploreDock = app.buttons["dock-explore"]
        XCTAssertTrue(exploreDock.waitForExistence(timeout: 8))
        exploreDock.tap()
        let allMoney = app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", "All money")).firstMatch
        XCTAssertTrue(allMoney.waitForExistence(timeout: 8))
        allMoney.tap()
        XCTAssertTrue(app.navigationBars["Your money"].waitForExistence(timeout: 5))
        for c in cards {
            let card = app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", c.card)).firstMatch
            var tries = 0
            while !(card.exists && card.isHittable) && tries < 12 { app.swipeUp(velocity: .slow); tries += 1 }
            tries = 0
            while !(card.exists && card.isHittable) && tries < 6 { app.swipeDown(velocity: .slow); tries += 1 }
            XCTAssertTrue(card.isHittable, "Card \(c.card) not found")
            card.tap()
            XCTAssertTrue(app.navigationBars[c.title].waitForExistence(timeout: 8),
                          "\(c.card) should open \(c.title); nav bars: \(app.navigationBars.allElementsBoundByIndex.map(\.identifier))")
            app.navigationBars.buttons.element(boundBy: 0).tap()
            XCTAssertTrue(app.navigationBars["Your money"].waitForExistence(timeout: 5), "Back from \(c.title) should land on Your money")
        }
    }
}

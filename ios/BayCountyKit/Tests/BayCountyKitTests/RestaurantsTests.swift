import XCTest
@testable import BayCountyKit

/// The Restaurants screen against the published datasets (same order and wording as site/restaurants_page.py).
final class RestaurantsTests: XCTestCase {
    private func rows(_ id: String) throws -> [Row] {
        let url = DataTests.downloads.appendingPathComponent("\(id).json")
        guard FileManager.default.fileExists(atPath: url.path) else { throw XCTSkip("site build not present") }
        return try Row.decodeList(Data(contentsOf: url))
    }

    func testListLatestFirstAndLastInspectionIsNewest() throws {
        let r = try rows("restaurants"), i = try rows("restaurant-inspections")
        let list = Restaurants.list(r, today: "2026-10-28")
        XCTAssertFalse(list.isEmpty)
        XCTAssertTrue(list.allSatisfy { $0.bool("licensed_now") == true })
        let dates = list.map { $0.string("last_inspection") ?? "" }
        XCTAssertEqual(dates, dates.sorted(by: >))
        // the dataset's last_inspection is the newest visit (it once read the oldest)
        let one = try XCTUnwrap(list.first { ($0.number("inspections") ?? 0) > 5 })
        let visits = Restaurants.inspections(i, license: one.string("license_number") ?? "")
        XCTAssertEqual(visits.first?.string("date"), one.string("last_inspection"))
        XCTAssertEqual(Restaurants.strip(one.string("recent_results")).count, 6)
        XCTAssertTrue(Restaurants.list(r, show: .gone, today: "2026-10-28").allSatisfy { $0.bool("licensed_now") == false })
        XCTAssertTrue(Restaurants.list(r, show: .follow, today: "2026-10-28").allSatisfy { ["warning", "fine", "closed"].contains($0.string("last_result_level") ?? "") })
        XCTAssertFalse(Restaurants.cities(r).contains("Panama City Bch"))
    }

    func testWordsAndStrip() {
        XCTAssertEqual(Restaurants.strip("ok warning closed"), ["", "", "", "closed", "warning", "ok"])
        XCTAssertEqual(Restaurants.shortResult("Ordered closed (emergency order)"), "Closed by the state")
        XCTAssertEqual(Restaurants.tone("fine"), .bad)
        XCTAssertEqual(Restaurants.dateLabel("2026-10-27"), "Oct 27, 2026")
        XCTAssertEqual(Restaurants.yearAgo("2026-10-28"), "2025-10-28")
        let row = Row(id: 0, values: ["business_name": .string("Red Star"), "last_inspection": .string("2026-10-27"), "last_result": .string("Met inspection standards"),
                                      "closures": .number(2), "last_closure": .string("2026-08-26"), "inspections": .number(27)])
        XCTAssertEqual(Restaurants.summary(row), "Last inspected Oct 27, 2026: met inspection standards. The state has closed it twice since 2016, most recently Aug 26, 2026. 27 inspections on file.")
        XCTAssertEqual(Restaurants.inspectionsPath("1305433"), "/api/v1/datasets/restaurant-inspections?license_number=1305433&sort=-date&limit=1000")
    }

    func testOneListChipsWeekAndProblems() throws {
        let r = try rows("restaurants"), w = try rows("restaurant-weeks"), p = try rows("restaurant-problems")
        let today = "2026-12-15"
        // the closed chip lists the newest closure first, the new chip the newest opening first
        let closed = Restaurants.list(r, show: .closed, today: today).map { $0.string("last_closure") ?? "" }
        XCTAssertEqual(closed, closed.sorted(by: >))
        let opened = Restaurants.list(r, show: .new, today: today).map { $0.string("opened") ?? "" }
        XCTAssertEqual(opened, opened.sorted(by: >))
        let n = Restaurants.counts(r, today: today)
        XCTAssertEqual(n[.latest], Restaurants.list(r, today: today).count)
        XCTAssertEqual(n[.closed], closed.count)
        // a city with nothing that matches falls back to the county
        let fb = Restaurants.listOrCounty(r, query: "a", city: "Nowhere", today: today)
        XCTAssertTrue(fb.noneInCity)
        XCTAssertFalse(fb.rows.isEmpty)
        XCTAssertFalse(Restaurants.listOrCounty(r, city: "Panama City", today: today).noneInCity)
        let line = try XCTUnwrap(Restaurants.weekLine(w))
        XCTAssertFalse(line.start.isEmpty)
        XCTAssertNotNil(line.routinePercent)
        let top = Restaurants.problems(p)
        XCTAssertLessThanOrEqual(top.count, 10)
        XCTAssertTrue(top.allSatisfy { $0.bool("fire_safety") != true })
        // the shared summary is the dataset's words
        let one = try XCTUnwrap(r.first { ($0.string("summary") ?? "").isEmpty == false })
        XCTAssertEqual(Restaurants.summary(one), one.string("summary"))
    }

    func testClosureWords() {
        let back = Row(id: 0, values: ["last_closure": .string("2026-08-21"), "last_closure_reopened": .string("2026-08-21"),
                                       "last_closure_high_priority": .number(2), "last_closure_items": .string("Handwashing and hygiene; Roaches, rodents or other pests (3)")])
        XCTAssertEqual(Restaurants.closureStatus(back).text, "Reopened Aug 21, 2026 (same day)")
        XCTAssertEqual(Restaurants.closureFound(back), "2 high priority. Handwashing and hygiene, Roaches, rodents or other pests (3)")
        let shut = Row(id: 1, values: ["last_closure": .string("2026-12-09"), "last_result_level": .string("closed"), "last_inspection": .string("2026-12-10")])
        XCTAssertEqual(Restaurants.closureStatus(shut).text, "Still closed as of Dec 10, 2026")
        XCTAssertEqual(Restaurants.closureStatus(Row(id: 2, values: [:])).text, "No reopening visit on file yet")
        XCTAssertEqual(Restaurants.countLabel(10, city: "", show: .closed), "10 places closed by the state in the last 12 months, newest first")
        XCTAssertEqual(Restaurants.countLabel(316, city: "Panama City", show: .latest), "316 places in Panama City, latest inspected first")
    }

    func testDecodesApiAndDownloadShapes() throws {
        let api = Data(#"{"data":[{"license_number":"1"}],"meta":{"total":1}}"#.utf8), plain = Data(#"[{"license_number":"1"}]"#.utf8)
        XCTAssertEqual(try Row.decodeRows(api).first?.string("license_number"), "1")
        XCTAssertEqual(try Row.decodeRows(plain).first?.string("license_number"), "1")
    }
}

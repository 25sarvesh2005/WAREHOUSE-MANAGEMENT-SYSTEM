import { test, expect } from "@playwright/test";
import { injectAuthSession, setupStandardApiMocks } from "./helpers/auth";

test.describe("Audit Regressions Verification", () => {
  test.beforeEach(async ({ page }) => {
    await setupStandardApiMocks(page);
    await injectAuthSession(page);
  });

  test("health status endpoint routes via /api/v1/health/status and shows real head revision", async ({
    page,
  }) => {
    let hitApiHealthStatus = false;
    await page.route(/\/api\/v1\/health\/status/, async (route) => {
      hitApiHealthStatus = true;
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          status: "HEALTHY",
          service: "whitfield-warehouse-operations",
          version: "0.1.0",
          app_env: "development",
          database: { status: "connected", latency_ms: 2.1 },
          alembic_head: "j0k1l2m3n4o5",
          ai: { status: "HEALTHY", provider: "google_genai", model: "gemini-2.5-flash" },
          warnings: [],
        }),
      });
    });

    await page.goto("/admin");
    await page.locator("text=Controlled Launch & Health").first().click();

    expect(hitApiHealthStatus).toBe(true);
    await expect(page.locator("text=j0k1l2m3n4o5").first()).toBeVisible();
  });

  test("warehouses table renders dash placeholders rather than fabricated Reno NV values", async ({
    page,
  }) => {
    await page.route(/\/api\/v1\/warehouses/, async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify([
          {
            id: "wh-cmh-null",
            code: "CMH-TEST",
            name: "Columbus Null Fields Hub",
            city: null,
            state: null,
            timezone: "America/New_York",
            utilization: null,
          },
        ]),
      });
    });

    await page.goto("/admin");
    await page.locator("text=Warehouses").first().click();
    const row = page.locator("tr", { hasText: "CMH-TEST" });
    await expect(row).toBeVisible();
    await expect(row).not.toContainText("Reno");
    await expect(row).not.toContainText("NV");
    await expect(row).not.toContainText("70%");
  });

  test("receipt creation sends canonical DROP_OFF_TICKET source_type", async ({ page }) => {
    let createdSourceType: string | undefined;
    await page.route(/\/api\/v1\/receipts/, async (route) => {
      if (route.request().method() === "POST") {
        const body = route.request().postDataJSON() as { source_type?: string };
        createdSourceType = body.source_type;
        await route.fulfill({
          status: 201,
          contentType: "application/json",
          body: JSON.stringify({
            id: "rec-drop-off",
            receipt_number: "REC-DROP-01",
            seller_id: "00000000-0000-0000-0000-000000000101",
            warehouse_id: "00000000-0000-0000-0000-000000000001",
            source_type: body.source_type,
            source_reference: "TICKET-2026-01",
            status: "DRAFT",
            created_at: new Date().toISOString(),
            lines: [],
          }),
        });
        return;
      }
      await route.fulfill({ status: 200, contentType: "application/json", body: "[]" });
    });

    await page.goto("/receipts");
    await page.getByRole("button", { name: /New Inbound Receipt/i }).click();
    await page.getByRole("button", { name: /Seller In-Person Drop-Off/i }).click();
    await page.getByLabel("Seller drop-off ticket number").fill("TICKET-2026-01");
    await page.getByRole("button", { name: /Create Inbound Draft/i }).click();

    expect(createdSourceType).toBe("DROP_OFF_TICKET");
  });

  test("return receive and disposition treat string 0.00 received_quantity as unset", async ({
    page,
  }) => {
    const returnId = "ret-zero-str-1";
    const lineId = "ret-line-1";
    const postedBodies: Array<{ lines?: Array<{ line_id: string; received_quantity: number }> }> =
      [];

    await page.route(new RegExp(`/api/v1/returns/${returnId}$`), async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          id: returnId,
          return_number: "RET-2026-900",
          seller_id: "00000000-0000-0000-0000-000000000101",
          warehouse_id: "00000000-0000-0000-0000-000000000001",
          status: "EXPECTED",
          created_at: new Date().toISOString(),
          lines: [
            {
              id: lineId,
              product_id: "00000000-0000-0000-0000-000000000201",
              expected_quantity: "5.00",
              received_quantity: "0.00",
              reason_code: "DEFECT",
            },
          ],
        }),
      });
    });

    await page.route(new RegExp(`/api/v1/returns/${returnId}/receive`), async (route) => {
      postedBodies.push(route.request().postDataJSON());
      await route.fulfill({ status: 200, contentType: "application/json", body: "{}" });
    });

    await page.goto(`/returns/${returnId}`);
    await page.getByRole("button", { name: /^Receive return$/i }).click();

    expect(postedBodies[0]?.lines).toEqual([{ line_id: lineId, received_quantity: 5 }]);
  });

  test("webhooks panel renders redacted secret cleanly and opens confirmation dialog on delete", async ({
    page,
  }) => {
    await page.route(/\/api\/v1\/webhooks\/subscriptions(?!\/)/, async (route) => {
      if (route.request().method() === "GET") {
        await route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify([
            {
              id: "sub-redacted-1",
              tenant_id: "GLOBAL",
              url: "https://hooks.example.com/events",
              secret: null,
              event_types: ["*"],
              status: "ACTIVE",
              description: "Redacted test target",
              created_at: new Date().toISOString(),
            },
          ]),
        });
        return;
      }
      await route.fallback();
    });

    await page.goto("/admin");
    await page.locator("text=Webhooks & Integrations").first().click();

    await expect(page.locator("text=Stored redacted").first()).toBeVisible();
    await page.getByRole("button", { name: /Delete subscription sub-redacted-1/i }).click();
    await expect(page.getByRole("heading", { name: /Delete Webhook Subscription/i })).toBeVisible();
  });

  test("AI assistant domain tabs switch cleanly away from Voice Dock and Audit categories align", async ({
    page,
  }) => {
    await page.goto("/ai-assistant");
    await page.getByRole("button", { name: /Voice Dock/i }).click();
    await page.getByRole("button", { name: /Inventory & Stock/i }).click();

    await expect(
      page.getByRole("button", { name: /Inventory & Stock/i }),
    ).toHaveAttribute("aria-pressed", "true");

    await page.goto("/admin");
    await page.locator("text=AI Audit & Provider Health").first().click();
    await expect(page.locator("option[value='INVENTORY_LOOKUP']")).toBeAttached();
    await expect(page.locator("option[value='INVENTORY_AVAILABILITY']")).toHaveCount(0);
  });
});

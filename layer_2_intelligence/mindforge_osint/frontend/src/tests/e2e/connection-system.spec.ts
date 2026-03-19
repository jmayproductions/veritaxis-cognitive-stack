import { test, expect } from '@playwright/test';

/**
 * Production E2E Tests for Connection System
 * 
 * Tests the complete connection workflow:
 * 1. Drag from node handle
 * 2. Live preview visible during drag
 * 3. Connection created on release
 * 4. Edge reconnection functionality
 */

test.describe('React Flow Connection System', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the app
    await page.goto('http://localhost:5173');
    
    // Wait for React Flow to be ready
    await page.waitForSelector('.react-flow');
    await page.waitForTimeout(1000); // Allow graph to stabilize
  });

  test('should show connection line preview when dragging from handle', async ({ page }) => {
    // Find the first node
    const firstNode = page.locator('.react-flow__node').first();
    await expect(firstNode).toBeVisible();

    // Get a source handle
    const sourceHandle = firstNode.locator('.react-flow__handle-right[data-handlepos="right"]');
    await expect(sourceHandle).toBeVisible();

    // Get handle position
    const handleBox = await sourceHandle.boundingBox();
    if (!handleBox) throw new Error('Handle not found');

    // Start dragging from handle
    await page.mouse.move(handleBox.x + handleBox.width / 2, handleBox.y + handleBox.height / 2);
    await page.mouse.down();

    // Move mouse to trigger connection line
    await page.mouse.move(handleBox.x + 200, handleBox.y + 100);
    await page.waitForTimeout(300);

    // Check if connection line is visible
    const connectionLine = page.locator('.react-flow__connectionline, .react-flow__connection');
    await expect(connectionLine).toBeVisible({ timeout: 2000 });

    // Verify connection line path exists
    const connectionPath = page.locator('.react-flow__connectionline path, .react-flow__connection path');
    await expect(connectionPath).toBeVisible();

    // Clean up
    await page.mouse.up();
  });

  test('should create edge when connection is completed', async ({ page }) => {
    // Count initial edges
    const initialEdges = await page.locator('.react-flow__edge').count();

    // Find two nodes
    const nodes = page.locator('.react-flow__node');
    const firstNode = nodes.nth(0);
    const secondNode = nodes.nth(1);

    // Get handles
    const sourceHandle = firstNode.locator('.react-flow__handle-right');
    const targetHandle = secondNode.locator('.react-flow__handle-left');

    const sourceBox = await sourceHandle.boundingBox();
    const targetBox = await targetHandle.boundingBox();

    if (!sourceBox || !targetBox) {
      throw new Error('Handles not found');
    }

    // Drag from source to target
    await page.mouse.move(
      sourceBox.x + sourceBox.width / 2,
      sourceBox.y + sourceBox.height / 2
    );
    await page.mouse.down();

    await page.mouse.move(
      targetBox.x + targetBox.width / 2,
      targetBox.y + targetBox.height / 2,
      { steps: 10 }
    );

    await page.waitForTimeout(200);
    await page.mouse.up();
    await page.waitForTimeout(500);

    // Count edges after connection
    const finalEdges = await page.locator('.react-flow__edge').count();
    
    // Should have one more edge
    expect(finalEdges).toBe(initialEdges + 1);
  });

  test('should display connection line with correct styling', async ({ page }) => {
    const firstNode = page.locator('.react-flow__node').first();
    const sourceHandle = firstNode.locator('.react-flow__handle-right').first();

    const handleBox = await sourceHandle.boundingBox();
    if (!handleBox) throw new Error('Handle not found');

    // Start dragging
    await page.mouse.move(handleBox.x + handleBox.width / 2, handleBox.y + handleBox.height / 2);
    await page.mouse.down();
    await page.mouse.move(handleBox.x + 150, handleBox.y + 50);
    await page.waitForTimeout(200);

    // Check for main line
    const mainLine = page.locator('.connection-main-line');
    await expect(mainLine).toBeVisible({ timeout: 1000 });

    // Check for ghost trail
    const ghostTrail = page.locator('.connection-ghost-trail');
    await expect(ghostTrail).toBeVisible({ timeout: 1000 });

    // Check for endpoint indicator
    const endpoint = page.locator('.connection-endpoint');
    await expect(endpoint).toBeVisible({ timeout: 1000 });

    await page.mouse.up();
  });

  test('should allow edge reconnection when dragging edge updater', async ({ page }) => {
    // First, create an edge
    const nodes = page.locator('.react-flow__node');
    const firstNode = nodes.nth(0);
    const secondNode = nodes.nth(1);

    const sourceHandle = firstNode.locator('.react-flow__handle-right').first();
    const targetHandle = secondNode.locator('.react-flow__handle-left').first();

    const sourceBox = await sourceHandle.boundingBox();
    const targetBox = await targetHandle.boundingBox();

    if (!sourceBox || !targetBox) throw new Error('Handles not found');

    // Create edge
    await page.mouse.move(sourceBox.x + sourceBox.width / 2, sourceBox.y + sourceBox.height / 2);
    await page.mouse.down();
    await page.mouse.move(targetBox.x + targetBox.width / 2, targetBox.y + targetBox.height / 2, { steps: 10 });
    await page.mouse.up();
    await page.waitForTimeout(500);

    // Hover over the edge to show updaters
    const edge = page.locator('.react-flow__edge').first();
    await edge.hover();
    await page.waitForTimeout(300);

    // Check if edge updater appears
    const edgeUpdater = page.locator('.react-flow__edgeupdater');
    const updaterCount = await edgeUpdater.count();
    
    if (updaterCount > 0) {
      // Edge updater is visible, try to drag it
      const updater = edgeUpdater.first();
      const updaterBox = await updater.boundingBox();

      if (updaterBox) {
        await page.mouse.move(updaterBox.x + updaterBox.width / 2, updaterBox.y + updaterBox.height / 2);
        await page.mouse.down();
        await page.mouse.move(updaterBox.x + 100, updaterBox.y + 100);
        await page.waitForTimeout(200);

        // Connection line should be visible during reconnection
        const connectionLine = page.locator('.react-flow__connectionline, .react-flow__connection');
        await expect(connectionLine).toBeVisible({ timeout: 1000 });

        await page.mouse.up();
      }
    }
  });

  test('should not pan canvas when dragging connection', async ({ page }) => {
    // Get initial viewport transform
    const reactFlow = page.locator('.react-flow__viewport');
    const initialTransform = await reactFlow.getAttribute('style');

    const firstNode = page.locator('.react-flow__node').first();
    const sourceHandle = firstNode.locator('.react-flow__handle-right').first();

    const handleBox = await sourceHandle.boundingBox();
    if (!handleBox) throw new Error('Handle not found');

    // Drag from handle
    await page.mouse.move(handleBox.x + handleBox.width / 2, handleBox.y + handleBox.height / 2);
    await page.mouse.down();
    await page.mouse.move(handleBox.x + 200, handleBox.y + 100, { steps: 10 });
    await page.waitForTimeout(200);
    await page.mouse.up();

    // Get viewport transform after drag
    const finalTransform = await reactFlow.getAttribute('style');

    // Viewport should not have changed (no panning during connection drag)
    expect(finalTransform).toBe(initialTransform);
  });

  test('should log connection events to console in debug mode', async ({ page }) => {
    const consoleLogs: string[] = [];

    page.on('console', (msg) => {
      const text = msg.text();
      if (text.includes('Connection Line Rendering')) {
        consoleLogs.push(text);
      }
    });

    const firstNode = page.locator('.react-flow__node').first();
    const sourceHandle = firstNode.locator('.react-flow__handle-right').first();

    const handleBox = await sourceHandle.boundingBox();
    if (!handleBox) throw new Error('Handle not found');

    await page.mouse.move(handleBox.x + handleBox.width / 2, handleBox.y + handleBox.height / 2);
    await page.mouse.down();
    await page.mouse.move(handleBox.x + 100, handleBox.y + 50);
    await page.waitForTimeout(500);
    await page.mouse.up();

    // Should have logged connection events (in dev mode)
    expect(consoleLogs.length).toBeGreaterThan(0);
  });
});

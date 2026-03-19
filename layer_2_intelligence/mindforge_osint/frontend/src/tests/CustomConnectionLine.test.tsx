import { describe, it, expect, vi } from 'vitest';
import { render } from '@testing-library/react';
import CustomConnectionLine from '../components/CustomConnectionLine';
import { Position } from 'reactflow';

/**
 * Production-Grade Unit Tests for CustomConnectionLine
 * 
 * Tests:
 * - Path generation and rendering
 * - Color mapping based on connection status
 * - Ghost trail and glow effects
 * - Debug logging in development mode
 */

describe('CustomConnectionLine', () => {
  const mockProps = {
    fromX: 100,
    fromY: 100,
    toX: 300,
    toY: 300,
    fromPosition: Position.Right,
    toPosition: Position.Left,
    connectionStatus: null,
  };

  it('should render connection line with correct coordinates', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} />
      </svg>
    );

    const paths = container.querySelectorAll('path');
    expect(paths.length).toBeGreaterThanOrEqual(2); // Ghost trail + main line
  });

  it('should use green color for valid connections', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} connectionStatus="valid" />
      </svg>
    );

    const mainLine = container.querySelector('.connection-main-line');
    expect(mainLine).toBeTruthy();
    expect(mainLine?.getAttribute('stroke')).toBe('#10b981'); // Emerald green
  });

  it('should use blue color for invalid connections', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} connectionStatus={null} />
      </svg>
    );

    const mainLine = container.querySelector('.connection-main-line');
    expect(mainLine).toBeTruthy();
    expect(mainLine?.getAttribute('stroke')).toBe('#3b82f6'); // Blue
  });

  it('should render ghost trail with correct opacity', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} />
      </svg>
    );

    const ghostTrail = container.querySelector('.connection-ghost-trail');
    expect(ghostTrail).toBeTruthy();
    expect(ghostTrail?.getAttribute('opacity')).toBe('0.3');
  });

  it('should render endpoint indicator circle', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} />
      </svg>
    );

    const circle = container.querySelector('.connection-endpoint');
    expect(circle).toBeTruthy();
    expect(circle?.getAttribute('cx')).toBe('300');
    expect(circle?.getAttribute('cy')).toBe('300');
    expect(circle?.getAttribute('r')).toBe('6');
  });

  it('should log debug information in development mode', () => {
    const consoleLogSpy = vi.spyOn(console, 'log').mockImplementation(() => {});
    
    // Force DEV mode for this test
    const originalDev = import.meta.env.DEV;
    Object.defineProperty(import.meta.env, 'DEV', {
      value: true,
      writable: true,
    });

    render(
      <svg>
        <CustomConnectionLine {...mockProps} />
      </svg>
    );

    expect(consoleLogSpy).toHaveBeenCalledWith(
      '🔗 Connection Line Rendering:',
      expect.objectContaining({
        from: { x: 100, y: 100 },
        to: { x: 300, y: 300 },
      })
    );

    // Restore
    Object.defineProperty(import.meta.env, 'DEV', {
      value: originalDev,
      writable: true,
    });
    consoleLogSpy.mockRestore();
  });

  it('should apply correct CSS classes for animations', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} />
      </svg>
    );

    const ghostTrail = container.querySelector('.connection-ghost-trail');
    const mainLine = container.querySelector('.connection-main-line');

    expect(ghostTrail?.classList.contains('connection-ghost-trail')).toBe(true);
    expect(mainLine?.classList.contains('connection-main-line')).toBe(true);
  });

  it('should handle different position combinations', () => {
    const positions = [
      { from: Position.Top, to: Position.Bottom },
      { from: Position.Left, to: Position.Right },
      { from: Position.Bottom, to: Position.Top },
      { from: Position.Right, to: Position.Left },
    ];

    positions.forEach(({ from, to }) => {
      const { container } = render(
        <svg>
          <CustomConnectionLine
            {...mockProps}
            fromPosition={from}
            toPosition={to}
          />
        </svg>
      );

      const paths = container.querySelectorAll('path');
      expect(paths.length).toBeGreaterThanOrEqual(2);
    });
  });

  it('should maintain proper z-index layering', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} />
      </svg>
    );

    const group = container.querySelector('.react-flow__connection');
    expect(group).toBeTruthy();
  });

  it('should render with drop-shadow filters', () => {
    const { container } = render(
      <svg>
        <CustomConnectionLine {...mockProps} />
      </svg>
    );

    const mainLine = container.querySelector('.connection-main-line');
    const circle = container.querySelector('.connection-endpoint');

    expect(mainLine?.getAttribute('style')).toContain('filter');
    expect(circle?.getAttribute('style')).toContain('filter');
  });
});

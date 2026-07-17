import React from 'react';
import { cn } from '../../utils/cn';

type BrandMarkVariant = 'icon-only' | 'full' | 'full-vertical';
type BrandMarkSize = 'sm' | 'md' | 'lg' | 'xl';

type BrandMarkProps = {
  /** Display variant */
  variant?: BrandMarkVariant;
  /** Size preset */
  size?: BrandMarkSize;
  /** Use dark-theme logo (gold on dark) even in light mode */
  forceDark?: boolean;
  /** Additional class on the wrapper */
  className?: string;
};

const ICON_SIZE: Record<BrandMarkSize, string> = {
  sm: 'h-6 w-6',
  md: 'h-8 w-8',
  lg: 'h-10 w-10',
  xl: 'h-14 w-14',
};

const FONT_SIZE: Record<BrandMarkSize, string> = {
  sm: 'text-xs',
  md: 'text-sm',
  lg: 'text-base',
  xl: 'text-xl',
};

const SUB_FONT_SIZE: Record<BrandMarkSize, string> = {
  sm: 'text-[7px]',
  md: 'text-[8px]',
  lg: 'text-[9px]',
  xl: 'text-[11px]',
};

/**
 * BrandMark — RuyiDailyStockAnalysis project logo component.
 *
 * Renders the Ruyi-scepter + candlestick icon mark with optional
 * "如意金股" Chinese and English text. Adapts to light/dark theme.
 *
 * Usage:
 *   <BrandMark variant="icon-only" size="md" />        // icon only (sidebar, favicon)
 *   <BrandMark variant="full" size="lg" />             // icon + text horizontal
 *   <BrandMark variant="full-vertical" size="xl" />    // icon + text stacked (login page)
 */
export const BrandMark: React.FC<BrandMarkProps> = ({
  variant = 'icon-only',
  size = 'md',
  forceDark = false,
  className,
}) => {
  // SVG path used for the icon image
  const iconPath = '/brand/icon.svg';

  if (variant === 'icon-only') {
    return (
      <div
        className={cn(
          'flex items-center justify-center rounded-2xl shadow-[0_8px_24px_var(--nav-brand-shadow)]',
          forceDark
            ? 'bg-[#0F172A] ring-1 ring-[#F0A030]/30'
            : 'bg-primary-gradient',
          ICON_SIZE[size],
          className,
        )}
        aria-label="如意金股"
      >
        <img
          src={iconPath}
          alt="如意金股"
          className={cn('h-[60%] w-[60%]', size === 'sm' && 'h-[55%] w-[55%]')}
        />
      </div>
    );
  }

  if (variant === 'full-vertical') {
    return (
      <div className={cn('flex flex-col items-center gap-3', className)}>
        <div
          className={cn(
            'flex items-center justify-center rounded-[1.75rem] shadow-[0_14px_40px_var(--nav-brand-shadow)]',
            forceDark
              ? 'bg-[#0F172A] ring-1 ring-[#F0A030]/30'
              : 'bg-primary-gradient',
            size === 'xl' ? 'h-20 w-20' : 'h-16 w-16',
          )}
        >
          <img src={iconPath} alt="如意金股" className="h-[55%] w-[55%]" />
        </div>
        <div className="flex flex-col items-center">
          <span
            className={cn(
              'font-extrabold tracking-wide',
              forceDark ? 'text-[#F8FAFC]' : 'text-foreground',
              FONT_SIZE[size],
            )}
            style={{ fontFamily: "system-ui, 'Microsoft YaHei', 'PingFang SC', sans-serif" }}
          >
            如意金股
          </span>
          <span
            className={cn(
              'font-semibold tracking-[0.25em]',
              forceDark ? 'text-[#94A3B8]' : 'text-muted-foreground',
              SUB_FONT_SIZE[size],
            )}
          >
            RUYIDAILYSTOCKANALYSIS
          </span>
        </div>
      </div>
    );
  }

  // variant === 'full' — horizontal icon + text
  return (
    <div className={cn('flex items-center gap-3', className)}>
      <div
        className={cn(
          'flex shrink-0 items-center justify-center rounded-2xl shadow-[0_8px_24px_var(--nav-brand-shadow)]',
          forceDark
            ? 'bg-[#0F172A] ring-1 ring-[#F0A030]/30'
            : 'bg-primary-gradient',
          ICON_SIZE[size],
        )}
      >
        <img src={iconPath} alt="如意金股" className="h-[60%] w-[60%]" />
      </div>
      <div className="flex flex-col min-w-0">
        <span
          className={cn(
            'font-extrabold tracking-wide leading-tight',
            forceDark ? 'text-[#F8FAFC]' : 'text-foreground',
            FONT_SIZE[size],
          )}
          style={{ fontFamily: "system-ui, 'Microsoft YaHei', 'PingFang SC', sans-serif" }}
        >
          如意金股
        </span>
        <span
          className={cn(
            'font-semibold tracking-[0.2em] leading-tight',
            forceDark ? 'text-[#94A3B8]' : 'text-muted-foreground',
            SUB_FONT_SIZE[size],
          )}
        >
          RUYIDAILYSTOCKANALYSIS
        </span>
      </div>
    </div>
  );
};

export default BrandMark;

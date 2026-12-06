import { ArrowUpRight, Globe } from "reicon-react";
import type { OfficialLink } from "@/catalog";
import { buttonVariants } from "@/components/ui/button";
import { REPO_URL } from "@/data";
import { useT } from "@/i18n";
import { cn } from "@/lib/utils";

// Tanda GitHub resmi (Octicons mark-github, lisensi MIT). Reicon tidak punya ikon merek GitHub,
// jadi tanda ini ditulis inline dan ikut warna teks lewat currentColor.
export function GitHubMark({ size = 18, className }: { size?: number; className?: string }) {
  return (
    <svg
      aria-hidden="true"
      focusable="false"
      data-icon="github"
      viewBox="0 0 16 16"
      width={size}
      height={size}
      fill="currentColor"
      className={className}
    >
      <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z" />
    </svg>
  );
}

// Tombol GitHub untuk repo skill-cheatsheet.
export function RepoButton({
  variant = "outline",
  size = "default",
  iconOnlyOnMobile = false,
  className,
}: {
  variant?: "default" | "outline";
  size?: "default" | "sm";
  iconOnlyOnMobile?: boolean;
  className?: string;
}) {
  const { t } = useT();
  const label = t.ui.github;
  const text = iconOnlyOnMobile ? <span className="sr-only sm:not-sr-only">{label}</span> : <span>{label}</span>;
  return (
    <a
      href={REPO_URL}
      target="_blank"
      rel="noreferrer"
      data-github="repo"
      className={cn(buttonVariants({ variant, size }), className)}
    >
      <GitHubMark />
      {text}
      <ArrowUpRight size={16} aria-hidden="true" className={iconOnlyOnMobile ? "max-sm:hidden" : undefined} />
    </a>
  );
}

// Tautan resmi sebuah entri katalog, sebagai tombol (halaman detail) atau tautan teks (kartu).
export function OfficialButton({
  link,
  label,
  as = "button",
  ariaLabel,
  className,
}: {
  link: OfficialLink;
  label: string;
  as?: "button" | "text" | "icon" | "plain";
  ariaLabel?: string;
  className?: string;
}) {
  const isGithub = link.kind === "github";
  const icon =
    isGithub ? (
      <GitHubMark size={as === "plain" ? 20 : 16} />
    ) : as === "plain" ? (
      <Globe size={20} aria-hidden="true" />
    ) : (
      <ArrowUpRight size={16} aria-hidden="true" />
    );
  const base =
    as === "plain"
      ? "inline-flex size-11 items-center justify-center text-ink"
      : as === "icon"
        ? buttonVariants({ variant: "outline", size: "icon" })
        : as === "button"
          ? buttonVariants({ variant: "outline", size: "sm" })
          : "inline-flex items-center gap-1.5 text-ink underline decoration-2 underline-offset-4";
  const name = ariaLabel ?? label;
  const iconOnly = as === "icon" || as === "plain";
  return (
    <a
      href={link.href}
      target="_blank"
      rel="noreferrer"
      data-official={link.kind}
      className={cn(base, className)}
      {...(iconOnly ? { "aria-label": name, title: name } : {})}
    >
      {icon}
      {iconOnly ? null : label}
    </a>
  );
}

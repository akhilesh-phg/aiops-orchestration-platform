"use client";

import type { ReactNode } from "react";

export interface ResponsiveColumn<T> {
  key: string;
  header: string;
  headerTooltip?: string;
  className?: string;
  /** Hide on mobile card layout unless marked primary */
  primary?: boolean;
  render: (row: T) => ReactNode;
}

interface ResponsiveTableProps<T> {
  columns: ResponsiveColumn<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  onRowClick?: (row: T) => void;
  emptyMessage?: string;
}

export function ResponsiveTable<T>({
  columns,
  rows,
  rowKey,
  onRowClick,
  emptyMessage = "No records found",
}: ResponsiveTableProps<T>) {
  if (rows.length === 0) {
    return <p className="py-8 text-center text-sm text-muted-foreground">{emptyMessage}</p>;
  }

  return (
    <>
      <div className="hidden overflow-x-auto md:block">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border text-left text-muted-foreground">
              {columns.map((col) => (
                <th key={col.key} className={`px-3 py-2 font-medium ${col.className ?? ""}`}>
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr
                key={rowKey(row)}
                className={`border-b border-border/60 ${onRowClick ? "cursor-pointer hover:bg-muted/50" : ""}`}
                onClick={onRowClick ? () => onRowClick(row) : undefined}
              >
                {columns.map((col) => (
                  <td key={col.key} className={`px-3 py-3 ${col.className ?? ""}`}>
                    {col.render(row)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="space-y-3 md:hidden">
        {rows.map((row) => (
          <div
            key={rowKey(row)}
            role={onRowClick ? "button" : undefined}
            tabIndex={onRowClick ? 0 : undefined}
            onClick={onRowClick ? () => onRowClick(row) : undefined}
            onKeyDown={
              onRowClick
                ? (e) => {
                    if (e.key === "Enter" || e.key === " ") onRowClick(row);
                  }
                : undefined
            }
            className={`rounded-lg border border-border bg-card p-4 ${onRowClick ? "cursor-pointer active:bg-muted/50" : ""}`}
          >
            {columns.map((col) => (
              <div
                key={col.key}
                className={`flex justify-between gap-2 py-1 text-sm ${col.primary === false ? "text-muted-foreground" : ""}`}
              >
                <span className="shrink-0 font-medium text-muted-foreground">{col.header}</span>
                <span className="text-right">{col.render(row)}</span>
              </div>
            ))}
          </div>
        ))}
      </div>
    </>
  );
}

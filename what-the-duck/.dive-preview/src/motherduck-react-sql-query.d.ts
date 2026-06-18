declare module "@motherduck/react-sql-query" {
  export function useSQLQuery<T = any>(sql: string): { data: T[]; isLoading: boolean; error: Error | null };
}

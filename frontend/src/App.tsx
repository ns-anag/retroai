import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { SprintSelectPage } from "./pages/dashboard/SprintSelectPage.tsx";
import { RetroSessionPage } from "./pages/retro/RetroSessionPage.tsx";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      retry: 1,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-space-950">
          <Routes>
            <Route path="/" element={<Navigate to="/sprints" replace />} />
            <Route path="/sprints" element={<SprintSelectPage />} />
            <Route path="/retro/:retroId" element={<RetroSessionPage />} />
          </Routes>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export { App };
export default App;

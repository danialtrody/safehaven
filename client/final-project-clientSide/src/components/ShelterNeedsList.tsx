import { useCallback, useEffect, useMemo } from "react";
import { useSearchParams, useNavigate, Link } from "react-router-dom";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  Typography,
  type SelectChangeEvent,
} from "@mui/material";
import { Inventory2Outlined } from "@mui/icons-material";
import { useNeeds } from "../hooks/useNeeds";
import type { NeedPriority } from "../types";
import { useAuth } from "../context/AuthContext";
import DeleteNeedButton from "./buttons/DeleteNeedButton";

const PRIORITIES: NeedPriority[] = ["LOW", "NORMAL", "HIGH", "CRITICAL"];

function isNeedPriority(value: string | null): value is NeedPriority {
  return value !== null && (PRIORITIES as readonly string[]).includes(value);
}

function priorityChipColor(
  priority: NeedPriority,
): "default" | "info" | "warning" | "error" {
  switch (priority) {
    case "LOW":
      return "default";
    case "NORMAL":
      return "info";
    case "HIGH":
      return "warning";
    case "CRITICAL":
      return "error";
    default:
      return "default";
  }
}

export type ShelterNeedsListProps = {
  shelterId: string;
};

export default function ShelterNeedsList({ shelterId }: ShelterNeedsListProps) {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const { user, isManager } = useAuth();
  const isCitizen = user?.role === "CITIZEN";
  const canManageNeeds =
    isManager &&
    user?.shelter_id != null &&
    String(user.shelter_id) === String(shelterId);

  const page = useMemo(() => {
    const n = parseInt(searchParams.get("page") ?? "1", 10);
    return Number.isFinite(n) && n >= 1 ? n : 1;
  }, [searchParams]);

  const priorityFilter = useMemo((): NeedPriority | "" => {
    const raw = searchParams.get("priority");
    return isNeedPriority(raw) ? raw : "";
  }, [searchParams]);

  const categoryFilter = useMemo(
    () => searchParams.get("category_id") ?? "",
    [searchParams],
  );

  const { needs, categories, loading, error, clearError, total, pageSize, refetch } = useNeeds(shelterId, {
    page,
    ...(priorityFilter ? { priority: priorityFilter } : {}),
    ...(categoryFilter ? { category_id: categoryFilter } : {}),
  });

  const categoryNameById = useMemo(() => {
    const map = new Map<string, string>();
    for (const c of categories) {
      map.set(c.id, c.name);
    }
    return map;
  }, [categories]);

  const updateQuery = useCallback(
    (patch: Record<string, string | null>) => {
      const next = new URLSearchParams(searchParams);
      for (const [key, value] of Object.entries(patch)) {
        if (value === null || value === "") {
          next.delete(key);
        } else {
          next.set(key, value);
        }
      }
      setSearchParams(next);
    },
    [searchParams, setSearchParams],
  );

  useEffect(() => {
    if (!searchParams.get("limit")) return;
    const next = new URLSearchParams(searchParams);
    next.delete("limit");
    setSearchParams(next, { replace: true });
  }, [searchParams, setSearchParams]);

  const totalPages = Math.max(1, Math.ceil(total / Math.max(1, pageSize)));

  const handlePriorityChange = (event: SelectChangeEvent<string>) => {
    const value = event.target.value;
    updateQuery({
      priority: value === "" ? null : value,
      page: "1",
    });
  };

  const handleCategoryChange = (event: SelectChangeEvent<string>) => {
    const value = event.target.value;
    updateQuery({
      category_id: value === "" ? null : value,
      page: "1",
    });
  };

  return (
    <Box sx={{ display: "flex", justifyContent: "center", py: 1, px: 2 }}>
      <Paper
        elevation={3}
        sx={{
          p: { xs: 2, sm: 4 },
          width: "100%",
          maxWidth: 720,
          borderRadius: 2,
        }}
      >
        <Box
          sx={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            mb: 3,
          }}
        >
          <Box
            sx={{
              bgcolor: "primary.main",
              borderRadius: "50%",
              p: 1.5,
              mb: 1,
              display: "flex",
            }}
          >
            <Inventory2Outlined sx={{ color: "white" }} />
          </Box>
          <Typography variant="h5" fontWeight={600}>
            Shelter needs
          </Typography>
          <Typography
            variant="body2"
            color="text.secondary"
            sx={{ mt: 0.5, textAlign: "center" }}
          >
            Requested items and quantities for this shelter.
          </Typography>
        </Box>

        <Stack
          direction={{ xs: "column", sm: "row" }}
          spacing={2}
          sx={{ mb: 3 }}
          useFlexGap
        >
          <FormControl size="small" sx={{ minWidth: 160, flex: 1 }}>
            <InputLabel id="need-filter-priority">Priority</InputLabel>
            <Select
              labelId="need-filter-priority"
              label="Priority"
              value={priorityFilter}
              onChange={handlePriorityChange}
              disabled={loading}
            >
              <MenuItem value="">All priorities</MenuItem>
              {PRIORITIES.map((p) => (
                <MenuItem key={p} value={p}>
                  {p}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 180, flex: 1 }}>
            <InputLabel id="need-filter-category">Category</InputLabel>
            <Select
              labelId="need-filter-category"
              label="Category"
              value={categoryFilter}
              onChange={handleCategoryChange}
              disabled={loading && categories.length === 0}
            >
              <MenuItem value="">All categories</MenuItem>
              {categories.map((c) => (
                <MenuItem key={c.id} value={c.id}>
                  {c.name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Stack>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={clearError}>
            {error.message}
          </Alert>
        )}

        {loading && (
          <Box sx={{ display: "flex", justifyContent: "center", py: 6 }}>
            <CircularProgress />
          </Box>
        )}

        {!loading && !error && needs.length === 0 && (
          <Alert severity="info" sx={{ borderRadius: 2 }}>
            No needs match the current filters, or this shelter has not posted
            any needs yet.
          </Alert>
        )}

        {!loading && needs.length > 0 && (
          <Stack spacing={2}>
            {needs.map((need) => {
              const filled = need.current_quantity + need.quantity_pledged;
              const status =
                need.current_quantity >= need.quantity_needed
                  ? 'FULFILLED'
                  : filled >= need.quantity_needed
                  ? 'IN PROGRESS'
                  : 'OPEN';
              const statusColor =
                status === 'FULFILLED' ? 'success' : status === 'IN PROGRESS' ? 'warning' : 'default';

              return (
              <Card key={need.id} variant="outlined" sx={{ borderRadius: 2 }}>
                <CardContent sx={{ "&:last-child": { pb: 2 } }}>
                  <Stack
                    direction="row"
                    alignItems="flex-start"
                    justifyContent="space-between"
                    gap={1}
                    sx={{ mb: 1 }}
                  >
                    <Typography
                      variant="subtitle1"
                      fontWeight={700}
                      sx={{ flex: 1 }}
                    >
                      {need.title}
                    </Typography>
                    <Stack direction="row" gap={0.5} flexShrink={0}>
                      <Chip
                        label={need.priority}
                        size="small"
                        color={priorityChipColor(need.priority)}
                        sx={{ fontWeight: 600 }}
                      />
                      <Chip
                        label={status}
                        size="small"
                        color={statusColor as 'success' | 'warning' | 'default'}
                        variant="outlined"
                        sx={{ fontWeight: 600 }}
                      />
                    </Stack>
                  </Stack>
                  <Chip
                    label={
                      categoryNameById.get(need.category_id) ??
                      "Unknown category"
                    }
                    size="small"
                    variant="outlined"
                    sx={{ mb: 1.5 }}
                  />
                  <Typography
                    variant="body2"
                    color="text.secondary"
                    sx={{ mb: 1.5, whiteSpace: "pre-wrap" }}
                  >
                    {need.description}
                  </Typography>

                  <Stack spacing={0.25} sx={{ mb: 1.5 }}>
                    <Typography variant="body2" color="text.secondary">
                      <strong>Needed:</strong> {need.quantity_needed}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      <strong>Pledged:</strong> {need.quantity_pledged}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      <strong>On hand:</strong> {need.current_quantity}
                    </Typography>
                  </Stack>
                  <Stack
                    direction="row"
                    spacing={1}
                    flexWrap="wrap"
                    sx={{ alignSelf: "flex-start" }}
                  >
                    <Button
                      component={Link}
                      to={`/shelters/${shelterId}/needs/${need.id}`}
                      size="small"
                    >
                      View details
                    </Button>
                    {canManageNeeds && (
                      <>
                        <Button
                          component={Link}
                          to={`/shelters/${shelterId}/needs/${need.id}/edit`}
                          size="small"
                          variant="outlined"
                        >
                          Edit
                        </Button>
                        <DeleteNeedButton
                          shelterId={shelterId}
                          needId={need.id}
                          needTitle={need.title}
                          quantityPledged={need.quantity_pledged}
                          onDeleted={refetch}
                          label="Delete"
                          size="small"
                          variant="outlined"
                        />
                      </>
                    )}
                  </Stack>
                </CardContent>
                {isCitizen && (
                  <Button
                    variant="outlined"
                    size="small"
                    fullWidth
                    onClick={() =>
                      navigate(`/shelters/${shelterId}/needs/${need.id}/pledges`)
                    }
                  >
                    Add Pledge
                  </Button>
                )}
              </Card>
              );
            })}
          </Stack>
        )}

        {!loading && !error && total > 0 && (
          <Stack
            direction={{ xs: "column", sm: "row" }}
            alignItems="center"
            justifyContent="space-between"
            spacing={2}
            sx={{ mt: 3 }}
          >
            <Typography variant="body2" color="text.secondary">
              Page {page} of {totalPages} · {total} total
            </Typography>
            <Stack direction="row" spacing={1}>
              <Button
                variant="outlined"
                size="small"
                disabled={page <= 1}
                onClick={() => updateQuery({ page: String(page - 1) })}
              >
                Previous
              </Button>
              <Button
                variant="outlined"
                size="small"
                disabled={page >= totalPages}
                onClick={() => updateQuery({ page: String(page + 1) })}
              >
                Next
              </Button>
            </Stack>
          </Stack>
        )}
      </Paper>
    </Box>
  );
}

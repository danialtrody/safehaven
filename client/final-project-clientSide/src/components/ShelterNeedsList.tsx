import { useCallback, useEffect, useMemo, useRef, useState } from "react";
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
import { useNeedsInfinite } from "../hooks/useNeeds";
import type { NeedPriority } from "../types";
import { useAuth } from "../context/AuthContext";
import DeleteNeedButton from "./buttons/DeleteNeedButton";
import { uniformStatusChipSx } from "../theme/statusChipSx";
import FilterSelectApplyRow, {
  filterSelectFirstSx,
  filterSelectSecondSx,
} from "./filters/FilterSelectApplyRow";

const PRIORITIES: NeedPriority[] = ["CRITICAL", "HIGH", "NORMAL", "LOW"];

/** MUI Select does not show the label when value is "" — use a sentinel for "All". */
const FILTER_ALL = "__all__" as const;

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

  const priorityFilter = useMemo((): NeedPriority | "" => {
    const raw = searchParams.get("priority");
    return isNeedPriority(raw) ? raw : "";
  }, [searchParams]);

  const categoryFilter = useMemo(
    () => searchParams.get("category_id") ?? "",
    [searchParams],
  );

  const [priorityDraft, setPriorityDraft] = useState<NeedPriority | typeof FILTER_ALL>(
    FILTER_ALL,
  );
  const [categoryDraft, setCategoryDraft] = useState<string>(FILTER_ALL);

  useEffect(() => {
    const raw = searchParams.get("priority");
    const cat = searchParams.get("category_id") ?? "";
    setPriorityDraft(isNeedPriority(raw) ? raw : FILTER_ALL);
    setCategoryDraft(cat || FILTER_ALL);
  }, [searchParams]);

  const { needs, categories, loading, error, hasMore, loadMore, removeNeed } = useNeedsInfinite(
    shelterId,
    priorityFilter || undefined,
    categoryFilter || undefined,
  );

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

  const applyFilters = useCallback(() => {
    updateQuery({
      priority: priorityDraft === FILTER_ALL ? null : priorityDraft,
      category_id: categoryDraft === FILTER_ALL ? null : categoryDraft,
    });
  }, [priorityDraft, categoryDraft, updateQuery]);

  // IntersectionObserver sentinel — triggers loadMore automatically
  const sentinelRef = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    if (!loadMore || !hasMore) return;
    const observer = new IntersectionObserver(
      (entries) => { if (entries[0].isIntersecting) loadMore(); },
      { threshold: 0.1 },
    );
    if (sentinelRef.current) observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [loadMore, hasMore]);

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
            {isCitizen
              ? "Browse what this shelter needs and pledge items you can provide."
              : "Requested items and quantities for your shelter."}
          </Typography>
        </Box>

        <FilterSelectApplyRow
          stackMb={3}
          onApply={applyFilters}
          first={
            <FormControl size="small" sx={filterSelectFirstSx}>
              <InputLabel id="need-filter-priority">Priority</InputLabel>
              <Select
                labelId="need-filter-priority"
                label="Priority"
                value={priorityDraft}
                onChange={(e: SelectChangeEvent<string>) =>
                  setPriorityDraft(e.target.value as NeedPriority | typeof FILTER_ALL)
                }
                disabled={loading && needs.length === 0}
              >
                <MenuItem value={FILTER_ALL}>All</MenuItem>
                {PRIORITIES.map((p) => (
                  <MenuItem key={p} value={p}>
                    {p}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          }
          second={
            <FormControl size="small" sx={filterSelectSecondSx}>
              <InputLabel id="need-filter-category">Category</InputLabel>
              <Select
                labelId="need-filter-category"
                label="Category"
                value={categoryDraft}
                onChange={(e: SelectChangeEvent<string>) =>
                  setCategoryDraft(e.target.value)
                }
                disabled={loading && categories.length === 0}
              >
                <MenuItem value={FILTER_ALL}>All</MenuItem>
                {categories.map((c) => (
                  <MenuItem key={c.id} value={c.id}>
                    {c.name}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          }
        />

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error.message}
          </Alert>
        )}

        {loading && needs.length === 0 && (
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

        {needs.length > 0 && (
          <Stack spacing={2}>
            {needs.map((need) => {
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
                      <Chip
                        label={need.priority}
                        size="small"
                        color={priorityChipColor(need.priority)}
                        sx={{ ...uniformStatusChipSx, flexShrink: 0 }}
                      />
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
                      {canManageNeeds && (
                        <>
                          <Button
                            component={Link}
                            to={`/shelters/${shelterId}/needs/${need.id}/edit`}
                            size="small"
                            variant="outlined"
                            color="primary"
                          >
                            Edit
                          </Button>
                          <DeleteNeedButton
                            shelterId={shelterId}
                            needId={need.id}
                            needTitle={need.title}
                            quantityPledged={need.quantity_pledged}
                            onDeleted={() => removeNeed(need.id)}
                            label="Delete"
                            size="small"
                            variant="outlined"
                          />
                        </>
                      )}
                    </Stack>
                  </CardContent>
                  {isCitizen && (
                    <Box sx={{ px: 2, pb: 2.5, pt: 0.5 }}>
                      <Button
                        variant="contained"
                        color="primary"
                        size="small"
                        fullWidth
                        onClick={() =>
                          navigate(
                            `/shelters/${shelterId}/needs/${need.id}/pledges`,
                          )
                        }
                      >
                        Add Pledge
                      </Button>
                    </Box>
                  )}
                </Card>
              );
            })}
          </Stack>
        )}

        <div ref={sentinelRef} />

        {loading && needs.length > 0 && (
          <Box sx={{ display: "flex", justifyContent: "center", py: 2 }}>
            <CircularProgress size={24} />
          </Box>
        )}
      </Paper>
    </Box>
  );
}

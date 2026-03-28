import { useEffect, useState, type ReactNode } from "react";
import { Navigate, useNavigate, useParams } from "react-router-dom";
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Divider,
  Paper,
  Stack,
  Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import EditOutlined from "@mui/icons-material/EditOutlined";
import DeleteNeedButton from "../components/buttons/DeleteNeedButton";
import { needApi } from "../api/need";
import { categoryApi } from "../api/category";
import { useAuth } from "../context/AuthContext";
import type { NeedPriority, NeedResponse } from "../types";

const PRIORITIES: NeedPriority[] = ["LOW", "NORMAL", "HIGH", "CRITICAL"];

function isNeedPriority(value: string): value is NeedPriority {
  return (PRIORITIES as readonly string[]).includes(value);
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

function DetailRow({ label, value }: { label: string; value: ReactNode }) {
  return (
    <Stack
      direction={{ xs: "column", sm: "row" }}
      spacing={0.5}
      sx={{ py: 0.75 }}
    >
      <Typography
        component="span"
        variant="body2"
        color="text.secondary"
        sx={{ minWidth: { sm: 160 }, fontWeight: 600 }}
      >
        {label}
      </Typography>
      <Typography component="span" variant="body2" sx={{ flex: 1 }}>
        {value}
      </Typography>
    </Stack>
  );
}

export default function NeedDetailsPage() {
  const { id: shelterId, needId } = useParams<{ id: string; needId: string }>();
  const navigate = useNavigate();
  const { isManager, user } = useAuth();
  const [need, setNeed] = useState<NeedResponse | null>(null);
  const [categoryLabel, setCategoryLabel] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!shelterId || !needId) {
      setLoading(false);
      setNeed(null);
      setCategoryLabel(null);
      setError(null);
      return;
    }

    let cancelled = false;
    (async () => {
      setLoading(true);
      setError(null);
      setNeed(null);
      setCategoryLabel(null);
      try {
        const needData = await needApi.getNeedById(shelterId, needId);
        if (cancelled) return;
        setNeed(needData);

        try {
          const catRes = await categoryApi.list();
          if (cancelled) return;
          const match = catRes.categories?.find(
            (c) => c.id === needData.category_id,
          );
          setCategoryLabel(match?.name ?? null);
        } catch {
          if (!cancelled) setCategoryLabel(null);
        }
      } catch (e) {
        if (!cancelled) {
          setNeed(null);
          setCategoryLabel(null);
          setError(
            e instanceof Error && e.message.trim()
              ? e.message.trim()
              : "Could not load need details",
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [shelterId, needId]);

  if (!shelterId || !needId) {
    return <Navigate to="/dashboard" replace />;
  }

  const backToNeeds = () => navigate(`/shelters/${shelterId}/needs`);

  if (loading) {
    return (
      <Box>
        <Box sx={{ maxWidth: 720, mx: "auto", px: 2, pt: 2 }}>
          <Button
            startIcon={<ArrowBackIcon />}
            onClick={backToNeeds}
            sx={{ mb: 1 }}
          >
            Back to needs list
          </Button>
        </Box>
        <Box sx={{ display: "flex", justifyContent: "center", py: 10 }}>
          <CircularProgress />
        </Box>
      </Box>
    );
  }

  if (error || !need) {
    return (
      <Box sx={{ maxWidth: 720, mx: "auto", py: 4, px: 2 }}>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={backToNeeds}
          sx={{ mb: 2 }}
        >
          Back to needs list
        </Button>
        <Alert severity="error">{error ?? "Need not found"}</Alert>
      </Box>
    );
  }

  const priority: NeedPriority = isNeedPriority(need.priority)
    ? need.priority
    : "NORMAL";

  const canEditNeed =
    isManager &&
    user?.shelter_id != null &&
    String(user.shelter_id) === String(shelterId);

  return (
    <Box sx={{ maxWidth: 720, mx: "auto", py: 2, px: 2 }}>
      <Stack
        direction={{ xs: "column", sm: "row" }}
        spacing={1}
        sx={{ mb: 1 }}
        alignItems={{ sm: "center" }}
      >
        <Button startIcon={<ArrowBackIcon />} onClick={backToNeeds}>
          Back to needs list
        </Button>
        {canEditNeed && (
          <>
            <Button
              variant="outlined"
              startIcon={<EditOutlined />}
              onClick={() =>
                navigate(`/shelters/${shelterId}/needs/${needId}/edit`)
              }
            >
              Edit need
            </Button>
            <DeleteNeedButton
              shelterId={shelterId}
              needId={needId}
              needTitle={need.title}
              quantityPledged={need.quantity_pledged}
              onDeleted={() => navigate(`/shelters/${shelterId}/needs`)}
              label="Delete need"
              variant="outlined"
            />
          </>
        )}
      </Stack>

      <Paper elevation={3} sx={{ p: { xs: 2, sm: 3 }, borderRadius: 2 }}>
        <Stack
          direction="row"
          alignItems="flex-start"
          justifyContent="space-between"
          gap={2}
          sx={{ mb: 2 }}
        >
          <Typography variant="h5" fontWeight={700} sx={{ flex: 1 }}>
            {need.title}
          </Typography>
          <Chip
            label={need.priority}
            color={priorityChipColor(priority)}
            sx={{ fontWeight: 600, flexShrink: 0 }}
          />
        </Stack>

        <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 0.5 }}>
          Description
        </Typography>
        <Typography variant="body1" sx={{ mb: 2, whiteSpace: "pre-wrap" }}>
          {need.description}
        </Typography>

        <Divider sx={{ my: 2 }} />

        <DetailRow label="Category" value={categoryLabel ?? need.category_id} />
        <DetailRow label="Quantity needed" value={need.quantity_needed} />
        <DetailRow label="Quantity pledged" value={need.quantity_pledged} />
        <DetailRow label="Current quantity" value={need.current_quantity} />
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
      </Paper>
    </Box>
  );
}

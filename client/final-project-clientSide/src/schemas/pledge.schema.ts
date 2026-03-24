import { z } from "zod";

export const pledgeSchema = z.object({
  quantity: z.coerce.number().int().min(1, "Quantity must be at least 1"),
  deadline: z.string().min(1, "Deadline is required"),
});

export type PledgeFormData = z.infer<typeof pledgeSchema>;

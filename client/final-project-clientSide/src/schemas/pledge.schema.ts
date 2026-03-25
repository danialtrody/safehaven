import { z } from "zod";

export const pledgeSchema = z.object({
  quantity: z.coerce.number().int().min(1, "Quantity must be at least 1"),
  deadline: z.string().min(1, "Deadline is required").refine((val) => {
    return new Date(val) > new Date(new Date().toDateString());
  }, "Deadline must be a future date"),
});

export type PledgeFormData = z.infer<typeof pledgeSchema>;

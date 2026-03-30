import { z } from 'zod';

const priorityEnum = z.enum(['LOW', 'NORMAL', 'HIGH', 'CRITICAL']);

export const createNeedSchema = z.object({
  title: z
    .string()
    .min(2, 'Title must be at least 2 characters')
    .max(100, 'Title must be at most 100 characters')
    .regex(/^[a-zA-Z\s]+$/, 'Title can only contain letters'),
  description: z
    .string()
    .min(2, 'Description must be at least 2 characters')
    .max(500, 'Description must be at most 500 characters'),
  category_id: z.string().uuid('Select a valid category'),
  quantity_needed: z.coerce
    .number({ error: 'Quantity needed is required' })
    .int('Must be a whole number')
    .min(1, 'Quantity needed must be at least 1'),
  current_quantity: z.coerce
    .number({ error: 'Current quantity is required' })
    .int('Must be a whole number')
    .min(0, 'Cannot be negative'),
  priority: priorityEnum,
});

export type CreateNeedFormData = z.infer<typeof createNeedSchema>;

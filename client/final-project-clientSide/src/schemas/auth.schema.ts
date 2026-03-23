import { z } from 'zod';
import { shelterSchema, phoneNumber } from './shelter.schema';

export const loginSchema = z.object({
  phone_number: phoneNumber,
  password: z.string().min(8, 'Password must be at least 8 characters'),
});

export const registerSchema = z.object({
  full_name: z.string()
    .min(2, 'Full name must be at least 2 characters')
    .max(50, 'Full name must be at most 50 characters')
    .regex(/^[a-zA-Z\s]+$/, 'Full name can only contain letters and spaces'),
  phone_number: phoneNumber,
  password: z.string().min(8, 'Password must be at least 8 characters').max(128, 'Password must be at most 128 characters'),
  confirm: z.string(),
  role: z.enum(['CITIZEN', 'MANAGER']),
  shelter: shelterSchema.optional(),
}).superRefine((data, ctx) => {
  if (data.password !== data.confirm) {
    ctx.addIssue({ code: 'custom', message: 'Passwords do not match', path: ['confirm'] });
  }
  if (data.role === 'MANAGER' && !data.shelter) {
    ctx.addIssue({ code: 'custom', message: 'Shelter details are required for managers', path: ['shelter'] });
  }
});

export type LoginFormData = z.infer<typeof loginSchema>;
export type RegisterFormData = z.infer<typeof registerSchema>;

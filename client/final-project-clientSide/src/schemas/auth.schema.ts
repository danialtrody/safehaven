import { z } from 'zod';
import { shelterSchema } from './shelter.schema';

export const loginSchema = z.object({
  phone_number: z.string().min(9, 'Phone number must be at least 9 digits').regex(/^\d+$/, 'Phone number must contain only digits'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
});

export const registerSchema = z.object({
  full_name: z.string().min(2, 'Full name must be at least 2 characters'),
  phone_number: z.string().min(9, 'Phone number must be at least 9 digits').regex(/^\d+$/, 'Phone number must contain only digits'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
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

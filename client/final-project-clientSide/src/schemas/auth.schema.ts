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

export const updateProfileSchema = z.object({
    full_name: z.string().min(2, 'Full name must be at least 2 characters'),
    phone_number: phoneNumber,
    new_password: z.string().optional(),
    confirm_password: z.string().optional(),
  })
  .superRefine((data, ctx) => {
    const hasNew = Boolean(data.new_password && data.new_password.length > 0);
    if (hasNew) {
      if ((data.new_password?.length ?? 0) < 8) {
        ctx.addIssue({
          code: 'custom',
          message: 'Password must be at least 8 characters',
          path: ['new_password'],
        });
      }
      if (data.new_password !== data.confirm_password) {
        ctx.addIssue({
          code: 'custom',
          message: 'Passwords do not match',
          path: ['confirm_password'],
        });
      }
    }
  });

export type LoginFormData = z.infer<typeof loginSchema>;
export type RegisterFormData = z.infer<typeof registerSchema>;
export type UpdateProfileFormData = z.infer<typeof updateProfileSchema>;

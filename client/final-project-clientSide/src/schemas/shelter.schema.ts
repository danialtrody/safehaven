import { z } from 'zod';

export const phoneNumber = z
  .string()
  .regex(/^\+?[0-9]{9,15}$/, 'Invalid phone number');

export const shelterSchema = z.object({
  name: z.string().min(2, 'Shelter name must be at least 2 characters'),
  address: z.object({
    street: z.string().min(2, 'Street is required'),
    city: z.string().min(2, 'City is required'),
    zip_code: z.string().min(3, 'Zip code is required'),
  }),
  latitude: z.coerce.number(),
  longitude: z.coerce.number(),
  max_capacity: z.coerce.number().int().min(1, 'Capacity must be at least 1'),
  status: z.enum(['OPEN', 'CLOSED', 'FULL'], { message: 'Status is required' }),
  is_wheelchair_accessible: z.boolean(),
  contact_phone: phoneNumber,
  pet_friendly: z.boolean(),
  opening_hours: z.string().min(1, 'Opening hours are required'),
});

export type ShelterFormData = z.infer<typeof shelterSchema>;

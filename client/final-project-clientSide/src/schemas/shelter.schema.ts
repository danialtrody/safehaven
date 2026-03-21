import { z } from 'zod';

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
  status: z.string().min(1, 'Status is required'),
  is_wheelchair_accessible: z.boolean(),
  contact_phone: z.string().min(9, 'Phone must be at least 9 digits').regex(/^\d+$/, 'Digits only'),
  pet_friendly: z.boolean(),
  opening_hours: z.string().min(1, 'Opening hours are required'),
});

export type ShelterFormData = z.infer<typeof shelterSchema>;

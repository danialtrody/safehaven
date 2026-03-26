// ── Shared domain types ───────────────────────────────────────

export type UserRole = 'CITIZEN' | 'MANAGER';

// ── Auth ──────────────────────────────────────────────────────

export interface RegisterRequest {
  full_name: string;
  password: string;
  phone_number: string;
  role: UserRole;
  shelter?: CreateShelterRequest;
}

export interface RegisterResponse {
  id: string;
  full_name: string;
  phone_number: string;
  role: UserRole;
  no_show_count: number;
}

export interface LoginRequest {
  phone_number: string;
  password: string;
}

export interface LoginResponse {
  id: string;
  full_name: string;
  phone_number: string;
  role: UserRole;
  is_blocked: boolean;
  no_show_count: number;
  shelter_id?: string;
}

/** PATCH /users/self — only send keys the user changed (all fields optional on wire). */
export interface UpdateProfileRequest {
  full_name?: string;
  phone_number?: string;
  password?: string;
}

/** Response from PATCH /users/self */
export interface UpdateProfileResponse {
  id: string;
  full_name: string;
  phone_number: string;
}

// ── Shelter ───────────────────────────────────────────────────

export type ShelterStatus = 'OPEN' | 'CLOSED' | 'FULL';

export interface ShelterAddress {
  street: string;
  city: string;
  zip_code: string;
}

export interface CreateShelterRequest {
  name: string;
  address: ShelterAddress;
  latitude: number;
  longitude: number;
  max_capacity: number;
  status: ShelterStatus;
  is_wheelchair_accessible: boolean;
  contact_phone: string;
  pet_friendly: boolean;
  opening_hours?: string;
}

export interface ShelterResponse {
  id: string;
  name: string;
  address: ShelterAddress;
  latitude: number;
  longitude: number;
  max_capacity: number;
  status: ShelterStatus;
  is_wheelchair_accessible: boolean;
  contact_phone: string;
  pet_friendly: boolean;
  opening_hours: string;
}

export interface SheltersListResponse {
  shelters: ShelterResponse[];
}

<<<<<<< feature/fe/lilian/create-need
// ── Needs (POST /shelters/{shelter_id}/needs) ─────────────────

export type NeedPriority = 'LOW' | 'NORMAL' | 'HIGH' | 'CRITICAL';

/** Matches server `CreateNeedRequestDTO` — `shelter_id` is only in the URL path. */
export interface CreateNeedRequest {
  title: string;
  description: string;
  category_id: string;
  quantity_needed: number;
  current_quantity: number;
  priority: NeedPriority;
}
=======
// ── Need ──────────────────────────────────────────────────────
export type NeedPriority = 'LOW' | 'NORMAL' | 'HIGH' | 'CRITICAL'
>>>>>>> main

export interface NeedResponse {
  id: string;
  title: string;
  description: string;
  category_id: string;
  quantity_needed: number;
  quantity_pledged: number;
  current_quantity: number;
<<<<<<< feature/fe/lilian/create-need
  priority: NeedPriority;
}

export interface NeedCategory {
  id: string;
  name: string;
}

/** GET /categories — matches `CategoriesListResponseDTO` */
export interface CategoryResponse {
  id: string;
  name: string;
}

export interface CategoriesListResponse {
  categories: CategoryResponse[];
  page: number;
  limit: number;
  total: number;
}

export interface NeedsListResponse {
  needs: NeedResponse[];
  categories: NeedCategory[];
  page: number;
  limit: number;
  total: number;
}
=======
  priority: NeedPriority 
}

// ── Pledge ────────────────────────────────────────────────────

export type PledgeStatus = 'ACTIVE' | 'CANCELLED' | 'FULFILLED' | 'PENDING' | 'EXPIRED';

export interface PledgeResponse {
  id: string;
  citizen_id: string;
  need_id: string;
  quantity: number;
  status: PledgeStatus;
  deadline: string;
}

export interface PledgesListResponse {
  pledges: PledgeResponse[];
}

export interface PledgeRequest {
  shelter_id: string;
  need_id: string
}
>>>>>>> main

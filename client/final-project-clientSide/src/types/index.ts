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
  shelter_id?: string;
  no_show_count?: number;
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
  is_blocked?: boolean;
}

export interface SheltersListResponse {
  shelters: ShelterResponse[];
  page: number;
  limit: number;
  total: number;
}

// ── Needs (POST /shelters/{shelter_id}/needs) ─────────────────

export type NeedPriority = 'LOW' | 'NORMAL' | 'HIGH' | 'CRITICAL';


export interface CreateNeedRequest {
  title: string;
  description: string;
  category_id: string;
  quantity_needed: number;
  current_quantity: number;
  priority: NeedPriority;
}

/** PATCH /shelters/{shelter_id}/needs/{need_id} — send only changed keys. */
export type UpdateNeedRequest = Partial<
  Pick<
    CreateNeedRequest,
    'title' | 'description' | 'category_id' | 'quantity_needed' | 'current_quantity' | 'priority'
  >
>;

export interface NeedResponse {
  id: string;
  title: string;
  description: string;
  category_id: string;
  quantity_needed: number;
  quantity_pledged: number;
  current_quantity: number;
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

/** POST /categories — matches `CreateCategoryRequestDTO` */
export interface CreateCategoryRequest {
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

// ── Pledge ────────────────────────────────────────────────────

export type PledgeStatus = 'ACTIVE' | 'CANCELLED' | 'FULFILLED' | 'PENDING' | 'EXPIRED' | 'DECLINED';

export interface PledgeResponse {
  id: string;
  citizen_id: string;
  need_id: string;
  need_title?: string;
  quantity: number;
  status: PledgeStatus;
  deadline: string;
}

export interface PledgesListResponse {
  pledges: PledgeResponse[];
}

export interface PaginatedPledgesResponse {
  pledges: PledgeResponse[];
  page: number;
  limit: number;
  total: number;
}

export interface CreatePledgeRequest {
  quantity: number;
  deadline: string;
}

export interface PledgesParams {
  page?: number;
  limit?: number;
  status?: PledgeStatus;
  category_id?: string;
}

export interface PledgeRequest {
  shelter_id: string;
  need_id: string
}

// ── Contributors ───────────────────────────────────────────────

export interface ContributorPledgeCounts {
  active: number;
  cancelled: number;
  fulfilled: number;
  pending: number;
  declined: number;
  expired: number;
}

export interface Contributor {
  id: string;
  full_name: string;
  phone_number: string;
  is_blocked: boolean;
  pledge_counts: ContributorPledgeCounts;
}

export interface ContributorsListResponse {
  contributors: Contributor[];
}

export interface BlockUserRequest {
  is_blocked: boolean;
}

export interface PledgeStatusResponse {
  id: string;
  status: PledgeStatus;
}
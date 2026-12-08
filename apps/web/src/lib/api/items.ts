import { getApiBaseUrl } from '$lib/config';
import { ApiError } from './errors';
import { buildProtoHeaders } from './proto.svelte';

export type ItemStatus = 'draft' | 'published' | 'archived';

export interface ItemResponse {
  id: string;
  slug: string;
  title: string;
  summary: string | null;
  price: string;
  status: ItemStatus;
  featured: boolean;
  created_at: string;
  updated_at: string;
}

export interface ItemCreatePayload {
  slug: string;
  title: string;
  summary?: string | null;
  price: string;
  status: ItemStatus;
  featured: boolean;
}

export type ItemPatchPayload = Partial<ItemCreatePayload>;

export interface ListItemsParams {
  title_like?: string;
  status?: ItemStatus | '';
  _sort?: 'title' | 'price' | 'status' | 'created_at';
  _order?: 'asc' | 'desc';
  _start?: number;
  _limit?: number;
}

export interface ItemsPage {
  items: ItemResponse[];
  total: number;
}

async function requestJson<T>(
  path: string,
  init: RequestInit = {}
): Promise<{ data: T; headers: Headers }> {
  const url = `${getApiBaseUrl()}${path}`;
  const response = await fetch(url, {
    ...init,
    headers: {
      Accept: 'application/json',
      ...(init.body ? { 'Content-Type': 'application/json' } : {}),
      ...buildProtoHeaders(),
      ...(init.headers as Record<string, string> | undefined)
    }
  });

  if (!response.ok) {
    let payload: unknown = null;
    try {
      payload = await response.json();
    } catch {
      payload = null;
    }
    throw new ApiError(response.status, `HTTP ${response.status}`, payload);
  }

  if (response.status === 204) {
    return { data: undefined as T, headers: response.headers };
  }

  const data = (await response.json()) as T;
  return { data, headers: response.headers };
}

/**
 * Typed facade aligned 1:1 with MyFastApi OpenAPI 3.1 /items routes.
 * After running `sync:api`, swap these calls to the generated SDK in `src/lib/api/generated/`.
 */
export const itemsApi = {
  async list(params: ListItemsParams = {}): Promise<ItemsPage> {
    const qs = new URLSearchParams();
    if (params.title_like?.trim()) qs.set('title_like', params.title_like.trim());
    if (params.status) qs.set('status', params.status);
    if (params._sort) qs.set('_sort', params._sort);
    if (params._order) qs.set('_order', params._order);
    if (params._start !== undefined) qs.set('_start', String(params._start));
    if (params._limit !== undefined) qs.set('_limit', String(params._limit));

    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    const { data, headers } = await requestJson<ItemResponse[]>(`/items${suffix}`);
    const totalHeader = headers.get('X-Total-Count');
    return {
      items: data,
      total: totalHeader !== null ? Number.parseInt(totalHeader, 10) : data.length
    };
  },

  async create(payload: ItemCreatePayload): Promise<ItemResponse> {
    const { data } = await requestJson<ItemResponse>('/items', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
    return data;
  },

  async patch(id: string, payload: ItemPatchPayload): Promise<ItemResponse> {
    const { data } = await requestJson<ItemResponse>(`/items/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(payload)
    });
    return data;
  },

  async remove(id: string): Promise<void> {
    await requestJson<void>(`/items/${id}`, { method: 'DELETE' });
  }
};

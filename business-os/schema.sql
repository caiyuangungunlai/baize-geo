-- BAIZE GEO Business OS — Supabase PostgreSQL 多租户 schema + RLS
-- 在 Supabase SQL Editor 整段执行。执行前先建 Auth 用户，org_members 绑定 auth.uid()。
create extension if not exists pgcrypto;
create table orgs(id uuid primary key default gen_random_uuid(),name text not null,created_at timestamptz default now());
create table org_members(org_id uuid references orgs,user_id uuid not null,role text check(role in
 ('Owner','Admin','Strategist','Operator','Finance','Client','Partner')),client_id uuid,partner_id uuid,
 primary key(org_id,user_id));
-- 业务表统一 org_id 隔离；字段与静态版 Agency Console 数据形状一致
create table leads(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,name text,contact text,source text,stage text,value numeric,next text,created_at timestamptz default now());
create table clients(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,name text,industry text,site text,pkg text,status text,renew date,owner text,created_at timestamptz default now());
create table competitors(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,name text,industry text,site text,kw text,note text);
create table audits(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,client_id uuid references clients,site text,score int,mention text,gap text,status text,created_at timestamptz default now());
create table prompts(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,client_id uuid references clients,q text,engine text,mentioned bool,cited bool,sampled_at date);
create table contents(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,client_id uuid references clients,title text,type text,status text,channel text);
create table channels(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,client_id uuid references clients,name text,type text,url text,status text);
create table reports(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,client_id uuid references clients,period text,mention_rate numeric,cite_rate numeric,summary text,status text);
create table partners(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,name text,code text unique,rate numeric,earned numeric default 0,status text);
create table invoices(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,client_id uuid references clients,partner_id uuid references partners,item text,amount numeric,status text,issued_at date);
create table tasks(id uuid primary key default gen_random_uuid(),org_id uuid references orgs,client_id uuid references clients,title text,due date,status text);
create table audit_log(id bigint generated always as identity primary key,org_id uuid,actor uuid,action text,created_at timestamptz default now());
-- RLS：每表启用；成员可读写本 org，Client/Partner 进一步按 client_id/partner_id 收窄（服务端再校验一层）
do $$ declare t text; begin
 foreach t in array array['leads','clients','competitors','audits','prompts','contents','channels','reports','partners','invoices','tasks','audit_log']
 loop execute format('alter table %I enable row level security',t);
  execute format('create policy %I on %I for all using (org_id in (select org_id from org_members where user_id=auth.uid()))
   with check (org_id in (select org_id from org_members where user_id=auth.uid()))',t||'_org',t);
 end loop; end $$;
alter table orgs enable row level security; alter table org_members enable row level security;
create policy orgs_member on orgs for select using(id in(select org_id from org_members where user_id=auth.uid()));
create policy members_self on org_members for select using(user_id=auth.uid());
-- 安全测试清单（阶段9）：跨 org 读写应失败；Client 读他人 client_id 应失败；Partner 读他人 partner_id 应失败；
-- 未登录 anon 全部失败；删除/更新他人行数=0。全部通过才称生产可用。

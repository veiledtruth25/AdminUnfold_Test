-- Enable UUID Extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ==========================
-- TABLE: mst_user
-- ==========================
-- CREATE TABLE mst_user (
--   user_id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
--   username varchar(150) NOT NULL UNIQUE,
--   first_name varchar(150),
--   last_name varchar(150),
--   email_addr varchar(254) UNIQUE,
--   user_addr text,
--   pass_hash varchar(255) NOT NULL,
--   is_active boolean NOT NULL DEFAULT true,
--   is_superuser boolean NOT NULL DEFAULT false,
--   created_at timestamptz DEFAULT now(),
--   created_by uuid,
--   updated_at timestamptz,
--   updated_by uuid,
--   last_login timestamptz
-- );

-- ==========================
-- TABLE: mst_role
-- ==========================
-- CREATE TABLE mst_role (
--   role_id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
--   role_name varchar(150) NOT NULL UNIQUE,
--   is_active boolean NOT NULL DEFAULT true,
--   created_at timestamptz DEFAULT now(),
--   created_by uuid,
--   updated_at timestamptz,
--   updated_by uuid
-- );

-- ==========================
-- TABLE: mst_module
-- ==========================
CREATE TABLE mst_module (
  module_id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
  module_key varchar(150) NOT NULL UNIQUE,
  module_label varchar(200) NOT NULL,
  description text,
  created_at timestamptz DEFAULT now()
);

-- ==========================
-- TABLE: permissions
-- ==========================
-- CREATE TABLE permissions (
--   permission_id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
--   module_id uuid NOT NULL REFERENCES mst_module(module_id) ON DELETE CASCADE,
--   can_create boolean NOT NULL DEFAULT false,
--   can_read boolean NOT NULL DEFAULT false,
--   can_update boolean NOT NULL DEFAULT false,
--   can_delete boolean NOT NULL DEFAULT false,
--   description text,
--   is_active boolean NOT NULL DEFAULT true,
--   created_at timestamptz DEFAULT now(),
--   created_by uuid,
--   updated_at timestamptz,
--   updated_by uuid
-- );

-- ==========================
-- TABLE: role_permissions
-- ==========================
-- CREATE TABLE role_permissions (
--   id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
--   role_id uuid NOT NULL REFERENCES mst_role(role_id) ON DELETE CASCADE,
--   permission_id uuid NOT NULL REFERENCES permissions(permission_id) ON DELETE CASCADE,
--   created_at timestamptz DEFAULT now(),
--   UNIQUE (role_id, permission_id)
-- );

-- ==========================
-- TABLE: user_roles
-- ==========================
-- CREATE TABLE user_roles (
--   id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
--   user_id uuid NOT NULL REFERENCES mst_user(user_id) ON DELETE CASCADE,
--   role_id uuid NOT NULL REFERENCES mst_role(role_id) ON DELETE CASCADE,
--   is_active boolean NOT NULL DEFAULT true,
--   created_at timestamptz DEFAULT now(),
--   UNIQUE (user_id, role_id)
-- );

-- ==========================
-- OPTIONAL: INSERT SAMPLE MODULES
-- ==========================
INSERT INTO mst_module (module_key, module_label, description)
VALUES 
 ('module_a', 'Module A', 'Example module A'),
 ('module_b', 'Module B', 'Example module B'),
 ('module_c', 'Module C', 'Example module C');

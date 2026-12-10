ALTER TABLE "CartItem" ADD COLUMN "selectedOptionsJson" TEXT NOT NULL DEFAULT '{}';
ALTER TABLE "OrderItem" ADD COLUMN "selectedOptionsJson" TEXT NOT NULL DEFAULT '{}';

DROP INDEX "CartItem_userId_productId_key";
CREATE UNIQUE INDEX "CartItem_userId_productId_selectedOptionsJson_key" ON "CartItem"("userId", "productId", "selectedOptionsJson");

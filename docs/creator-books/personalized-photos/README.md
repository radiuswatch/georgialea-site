# Personalized book: separate photo boxes for the child and the pet (2026-12-03)
Joseph: "I don't think we have it were the parents can add photos of the kid and pet we need that".
- /doglovers/personalized/ and /catlovers/personalized/ now have two boxes: "Photos of your child" and "Photos of your dog/cat"
  (up to 5 each, ST_PERS_BOX), plus "Your dog's/cat's name (optional)". At least one photo in either box is required.
- The cover preview uses the first child photo (or the first pet photo when no child photo is sent).
- Orders keep `photos` (child photos first, then pet photos) so store-img.php and sending work as before, and add
  `kid_n`, `pet_n`, `pet_name`. Admin shows a Child/Pet label under each photo; the new-order email gives the counts and pet name.
- Old pages posting photos[] still work (saved as untagged).
- Live backups: site-backups/creator-store-2026-12-03-before-kid-pet-photos.php, creator-shop-2026-12-03-before-kid-pet-photos.php.

## Sign-in button (2026-12-03)
Joseph: "there isn't a login button on the store". Store and personalized pages now show a white "🔑 Sign in · My orders" button in the header
(portal-creator-store-signin.diff). Backup: site-backups/creator-store-2026-12-03-before-signin-button.php.

## Saved-under email note (2026-12-03)
Joseph bought with one email but signed in to My orders with another. The thank-you page now says "Your order is saved under <email>. Sign in to My orders with this email";
the empty My orders page tells buyers to sign in with the email from their receipt. Backups: site-backups/*-2026-12-03-before-saved-email-note.php.

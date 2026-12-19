USE `Wep_project`;

CREATE TABLE IF NOT EXISTS `products` (
	`id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
	`name` VARCHAR(120) NOT NULL,
	`english_name` VARCHAR(120) NOT NULL DEFAULT '',
	`description` TEXT,
	`price` DECIMAL(10,2) NOT NULL,
	`light` ENUM('low','medium','bright','direct') NOT NULL,
	`difficulty` ENUM('easy','medium','hard') NOT NULL,
	`category` VARCHAR(60) NOT NULL,
	`pet_safe` TINYINT(1) NOT NULL DEFAULT 0,
	`icon` VARCHAR(16) NOT NULL DEFAULT '🪴',
	`created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `orders` (
	`id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
	`user_id` INT UNSIGNED NOT NULL,
	`customer_name` VARCHAR(100) NOT NULL,
	`phone` VARCHAR(20) NOT NULL,
	`address` VARCHAR(255) NOT NULL,
	`total` DECIMAL(10,2) NOT NULL,
	`status` VARCHAR(20) NOT NULL DEFAULT 'pending',
	`created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	PRIMARY KEY (`id`),
	KEY `idx_orders_user` (`user_id`),
	CONSTRAINT `fk_orders_user` FOREIGN KEY (`user_id`) REFERENCES `clients`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `order_items` (
	`id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
	`order_id` INT UNSIGNED NOT NULL,
	`product_id` INT UNSIGNED NULL,
	`product_name` VARCHAR(120) NOT NULL,
	`unit_price` DECIMAL(10,2) NOT NULL,
	`quantity` INT UNSIGNED NOT NULL,
	PRIMARY KEY (`id`),
	KEY `idx_items_order` (`order_id`),
	CONSTRAINT `fk_items_order` FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`) ON DELETE CASCADE,
	CONSTRAINT `fk_items_product` FOREIGN KEY (`product_id`) REFERENCES `products`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT IGNORE INTO `products` (`id`,`name`,`english_name`,`description`,`price`,`light`,`difficulty`,`category`,`pet_safe`,`icon`) VALUES
(1,'مونستيرا دليسيوسا','Monstera Deliciosa','أوراق استوائية كبيرة تضيف لمسة مميزة للصالة.',900,'bright','medium','نباتات داخلية',0,'🌿'),
(2,'بوتس متدلٍ','Golden Pothos','نبتة متدلية سريعة النمو ومناسبة للمبتدئين والرفوف.',240,'medium','easy','سهلة العناية',0,'🍃'),
(3,'نبات العنكبوت','Spider Plant','اختيار لطيف وسهل للبيت، ومصنف آمنًا للحيوانات الأليفة.',250,'medium','easy','آمنة للحيوانات',1,'🌱'),
(4,'جلد النمر','Snake Plant','يتحمل قلة الري والإضاءة الضعيفة، مناسب للمبتدئين.',620,'low','easy','سهلة العناية',0,'🪴'),
(5,'ألوفيرا','Aloe Vera','نبتة عصارية تحب الضوء القوي وتحتاج ريًا قليلًا.',180,'direct','easy','نباتات عصارية',0,'🌵'),
(6,'نخيل الأريكا','Areca Palm','نخيل داخلي يضيف إحساسًا استوائيًا ومصنف آمنًا للحيوانات.',1250,'bright','medium','آمنة للحيوانات',1,'🌴'),
(7,'زنبق السلام','Peace Lily','أوراق لامعة وأزهار بيضاء، ويفضل الرطوبة المنتظمة.',950,'medium','medium','نباتات داخلية',0,'🪻'),
(8,'مزيج عصاريات','Succulent Mix','مجموعة صغيرة ملونة تحتاج ماءً قليلًا وضوءًا جيدًا.',180,'direct','easy','نباتات عصارية',0,'🌵'),
(9,'فيكس ليراتا','Fiddle Leaf Fig','شجرة داخلية أنيقة لكنها حساسة لتغيير المكان والري الزائد.',1400,'bright','hard','نباتات داخلية',0,'🌳'),
(10,'كالاثيا','Calathea','أوراق مزخرفة تحتاج رطوبة عالية وماء بدون كلور.',700,'low','hard','آمنة للحيوانات',1,'🍀');

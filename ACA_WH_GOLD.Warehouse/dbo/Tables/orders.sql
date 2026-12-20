CREATE TABLE [dbo].[orders] (
    [order_id] VARCHAR (50) NOT NULL,
    [quantity] INT          NOT NULL
);


GO

ALTER TABLE [dbo].[orders]
    ADD PRIMARY KEY NONCLUSTERED ([order_id] ASC) NOT ENFORCED;


GO